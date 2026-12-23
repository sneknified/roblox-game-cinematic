-- director.luau: a film camera for a running Roblox playtest. Client only, nothing is saved in the place.
-- After `python studio.py`, in the playtest's Client: return require(game:GetObjects("rbxasset://cinematic/director.rbxmx")[1])   It stays in _G.Director.
-- Then: return _G.Director.check(SHOTS)   and   return _G.Director.film(SHOTS, OPTIONS)
-- A shot = { seconds = 3, points = { { at, lookAt, fov }, ... }, ease = "fly" | "in" | "out" | "inout",
--            look = "sunset" (light and sky of this shot, see LOOKS), roll = degrees at the end, shake = 0..1, focus = studs or "look", before = function, during = function(k, t) }
-- Two or more points make one smooth curve. Between shots the screen shows a magenta "clapper", so edit.py can cut by itself.
local Director = {}
local RunService, Lighting = game:GetService("RunService"), game:GetService("Lighting")
local player = game:GetService("Players").LocalPlayer
local camera = workspace.CurrentCamera

-- looks: light and sky, only in this playtest. Values a look leaves out stay as the game has them. Another look in every shot
-- makes one small map feel like many worlds. Sky = { colour at the horizon, colour above, moon or sun }: our own film sky
local rgb = Color3.fromRGB
local function world(horizon, top, moon, ambient, tint, clock, bright)
	return { Sky = { horizon, top, moon }, Lighting = { ClockTime = clock, Brightness = bright, ExposureCompensation = 0, OutdoorAmbient = ambient },
		Bloom = { Intensity = 0.5, Size = 24, Threshold = 1.7 }, Grade = { Contrast = 0.12, Saturation = 0.15, TintColor = tint }, Air = { Density = 0, Haze = 0, Glare = 0 } }
end
Director.LOOKS = {
	game = {},
	day = { Bloom = { Intensity = 0.5, Size = 24, Threshold = 1.7 }, Rays = { Intensity = 0.08, Spread = 0.8 }, Grade = { Contrast = 0.12, Saturation = 0.2 },
		Air = { Density = 0.26, Haze = 0.6, Glare = 0, Color = rgb(199, 220, 255), Decay = rgb(120, 170, 220) } },
	-- black sky, lamps and neon glow
	night = { noSky = true, Lighting = { ClockTime = 0, Brightness = 1.5, ExposureCompensation = 0.18, OutdoorAmbient = rgb(74, 88, 155) },
		Bloom = { Intensity = 0.45, Size = 24, Threshold = 1.8 }, Grade = { Contrast = 0.12, Saturation = 0.15, TintColor = rgb(226, 233, 255) },
		Air = { Density = 0.34, Haze = 1.6, Glare = 0, Color = rgb(110, 120, 210), Decay = rgb(60, 60, 150) } },
	sunset = world(rgb(255, 170, 90), rgb(120, 60, 150), rgb(255, 236, 170), rgb(150, 100, 110), rgb(255, 222, 200), 7.2, 2),
	blood = world(rgb(255, 60, 60), rgb(70, 0, 20), rgb(255, 80, 80), rgb(140, 60, 70), rgb(255, 190, 190), 14, 1.5),
	toxic = world(rgb(130, 255, 120), rgb(0, 60, 50), rgb(230, 255, 160), rgb(70, 130, 90), rgb(205, 255, 215), 14, 1.5),
	dream = world(rgb(255, 170, 225), rgb(110, 90, 230), rgb(255, 245, 255), rgb(150, 120, 170), rgb(255, 225, 248), 9, 2),
}
local CLASS = { Bloom = "BloomEffect", Rays = "SunRaysEffect", Grade = "ColorCorrectionEffect", Air = "Atmosphere", Depth = "DepthOfFieldEffect" }

local function catmull(a, b, c, d, t)
	return 0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - 3 * c + d - a) * t * t * t)
end
-- one value of a list of points at k = 0..1
local function along(list, k)
	if #list == 1 then
		return list[1]
	end
	local x = math.clamp(k, 0, 1) * (#list - 1)
	local i = math.min(math.floor(x) + 1, #list - 1)
	local function p(n)
		if n < 1 then
			return list[1] + (list[1] - list[2])
		elseif n > #list then
			return list[#list] + (list[#list] - list[#list - 1])
		end
		return list[n]
	end
	return catmull(p(i - 1), p(i), p(i + 1), p(i + 2), x - i + 1)
end
-- the same speed all the way, however far apart the points are
local function even(list)
	local steps, length = {}, 0
	for n = 0, 200 do
		local at = along(list, n / 200)
		if n > 0 then
			length += (at - steps[n].at).Magnitude
		end
		steps[n + 1] = { at = at, length = length }
	end
	return function(k)
		if length < 0.01 then
			return k
		end
		local want = math.clamp(k, 0, 1) * length
		for n = 2, #steps do
			if steps[n].length >= want then
				local a, b = steps[n - 1], steps[n]
				return (n - 2 + (want - a.length) / math.max(b.length - a.length, 1e-6)) / 200
			end
		end
		return 1
	end
end
local EASE = {
	fly = function(k) return k end,
	["in"] = function(k) return k * k end,
	out = function(k) return 1 - (1 - k) ^ 2 end,
	inout = function(k) return k * k * (3 - 2 * k) end,
}

-- a box of colour around the camera, with a moon that hangs in the picture. Returns the way to take it down
local function backdrop(horizon, top, moon, heading)
	local folder, panels, disc = Instance.new("Folder"), {}, nil
	folder.Name = "FilmSky"
	local function panel(place, colours)
		local part = Instance.new("Part")
		part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = true, false, false, false, false
		part.Size, part.Color, part.Parent = Vector3.new(2048, 2048, 1), top, folder
		local gui = Instance.new("SurfaceGui", part)
		gui.SizingMode, gui.CanvasSize, gui.LightInfluence, gui.MaxDistance = Enum.SurfaceGuiSizingMode.FixedSize, Vector2.new(512, 512), 0, 0
		local paint = Instance.new("Frame", gui)
		paint.Size, paint.BorderSizePixel, paint.BackgroundColor3 = UDim2.fromScale(1, 1), 0, Color3.new(1, 1, 1)
		local gradient = Instance.new("UIGradient", paint)
		gradient.Rotation, gradient.Color = 90, colours
		panels[part] = place
	end
	local fade = ColorSequence.new({ ColorSequenceKeypoint.new(0, top), ColorSequenceKeypoint.new(0.2, top:Lerp(horizon, 0.25)), ColorSequenceKeypoint.new(0.5, horizon), ColorSequenceKeypoint.new(1, horizon) })
	for side = 0, 3 do
		panel(CFrame.Angles(0, side * math.pi / 2, 0) * CFrame.new(0, 0, 1023), fade)
	end
	panel(CFrame.new(0, 1023, 0) * CFrame.Angles(-math.pi / 2, 0, 0), ColorSequence.new(top))
	if moon then
		disc = Instance.new("Part")
		disc.Anchored, disc.CanCollide, disc.CanQuery, disc.Transparency, disc.Size, disc.Parent = true, false, false, 1, Vector3.one, folder
		local gui = Instance.new("BillboardGui", disc)
		gui.Size, gui.LightInfluence, gui.MaxDistance = UDim2.fromScale(300, 300), 0, math.huge
		for i, size in { 1, 0.72, 0.5 } do
			local ring = Instance.new("Frame", gui)
			ring.AnchorPoint, ring.Position, ring.Size = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5), UDim2.fromScale(size, size)
			ring.BackgroundColor3, ring.BackgroundTransparency, ring.BorderSizePixel = moon, ({ 0.86, 0.72, 0 })[i], 0
			Instance.new("UICorner", ring).CornerRadius = UDim.new(1, 0)
		end
	end
	folder.Parent = workspace
	local flat = heading * Vector3.new(1, 0, 1)
	local direction = CFrame.Angles(0, math.rad(-9), 0) * (if flat.Magnitude > 0.01 then flat.Unit else -Vector3.zAxis) + Vector3.new(0, 0.34, 0)
	local follow = RunService.RenderStepped:Connect(function()
		local at = camera.CFrame.Position
		for part, place in panels do
			part.CFrame = CFrame.new(at) * place
		end
		if disc then
			disc.CFrame = CFrame.new(at + direction.Unit * 900)
		end
	end)
	return function()
		follow:Disconnect()
		folder:Destroy()
	end
end

-- is anything solid on the camera's way? "way is free" or a list of shot:point part
function Director.check(shots)
	local seen, bad = {}, {}
	local params = OverlapParams.new()
	params.FilterDescendantsInstances = { player.Character }
	for number, shot in shots do
		local spots = {}
		for i, point in shot.points do
			spots[i] = point[1]
		end
		for n = 0, 100 do
			for _, part in workspace:GetPartBoundsInRadius(along(spots, n / 100), 1.2, params) do
				local line = `shot {number} at {n} %: {part:GetFullName()}`
				if part.Transparency < 0.9 and not seen[number .. part:GetFullName()] then
					seen[number .. part:GetFullName()] = true
					table.insert(bad, line)
				end
			end
		end
	end
	return if #bad == 0 then "way is free" else table.concat(bad, "\n")
end

-- a lamp above a scene, for night looks; destroy it afterwards. Bright noobs and white parts burn out quickly: start at 2
function Director.lamp(from, to, brightness)
	local part = Instance.new("Part")
	part.Name, part.Anchored, part.CanCollide, part.CanQuery, part.Transparency, part.Size = "FilmLamp", true, false, false, 1, Vector3.one
	part.CFrame = CFrame.lookAt(from, to)
	local light = Instance.new("SpotLight", part)
	light.Face, light.Angle, light.Range, light.Brightness = Enum.NormalId.Front, 70, 50, brightness or 2
	light.Color, light.Shadows = Color3.fromRGB(255, 236, 200), true
	part.Parent = workspace
	return part
end

-- options: look = "night" for shots without their own (a name or a table like in LOOKS), slow = 2 (film at half speed, edit.py speeds it up: twice as smooth),
-- keepUi = true, hide = { Instances that must not be in the picture }
function Director.film(shots, options)
	options = options or {}
	local slow = options.slow or 1
	local undo, lit = {}, {} -- for the whole film, for the light of one shot
	local function set(object, key, value, list)
		local old = object[key]
		table.insert(list or undo, function()
			object[key] = old
		end)
		object[key] = value
	end
	local function back(list) -- as it was, the last change first
		for i = #list, 1, -1 do
			pcall(list[i])
		end
		table.clear(list)
	end
	local clapper = Instance.new("ScreenGui")
	clapper.Name, clapper.DisplayOrder, clapper.IgnoreGuiInset, clapper.ResetOnSpawn = "Clapper", 1e6, true, false
	local screen = Instance.new("Frame", clapper)
	screen.Size, screen.BorderSizePixel, screen.BackgroundColor3 = UDim2.fromScale(1, 1), 0, Color3.new(1, 0, 1)
	clapper.Parent = player.PlayerGui

	local function light(name, heading)
		back(lit)
		local look = if type(name) == "table" then name else assert(Director.LOOKS[name], `there is no look called {name}`)
		if look.noSky then
			for _, sky in Lighting:GetChildren() do
				if sky:IsA("Sky") then
					table.insert(lit, function() sky.Parent = Lighting end)
					sky.Parent = nil
				end
			end
		end
		if look.Sky then
			table.insert(lit, backdrop(look.Sky[1], look.Sky[2], look.Sky[3], heading))
		end
		for class, values in look do
			if class == "noSky" or class == "Sky" then
				continue
			end
			local object = if class == "Lighting" then Lighting else Lighting:FindFirstChildOfClass(CLASS[class])
			if not object then
				object = Instance.new(CLASS[class], Lighting)
				table.insert(lit, function() object:Destroy() end)
			end
			for key, value in values do
				set(object, key, value, lit)
			end
		end
	end
	local depth = Instance.new("DepthOfFieldEffect", Lighting)
	depth.Enabled = false
	table.insert(undo, function() depth:Destroy() end)
	for _, effect in Lighting:GetChildren() do
		if effect:IsA("DepthOfFieldEffect") and effect ~= depth then
			set(effect, "Enabled", false)
		end
	end
	if not options.keepUi then
		for _, gui in player.PlayerGui:GetChildren() do
			if gui:IsA("ScreenGui") and gui ~= clapper then
				set(gui, "Enabled", false)
			end
		end
		pcall(function() game:GetService("StarterGui"):SetCoreGuiEnabled(Enum.CoreGuiType.All, false) end)
		for _, gui in workspace:GetDescendants() do
			if gui:IsA("BillboardGui") or gui:IsA("ProximityPrompt") then
				set(gui, "Enabled", false)
			end
		end
	end
	for _, thing in options.hide or {} do
		for _, part in thing:GetDescendants() do
			if part:IsA("BasePart") or part:IsA("Decal") then
				set(part, if part:IsA("BasePart") then "LocalTransparencyModifier" else "Transparency", 1)
			elseif part:IsA("ParticleEmitter") or part:IsA("Beam") or part:IsA("Trail") or part:IsA("Light") then
				set(part, "Enabled", false)
			end
		end
	end
	local kind, frame, fov = camera.CameraType, camera.CFrame, camera.FieldOfView

	local log, problem, began = {}, nil, os.clock()
	for number, shot in shots do
		local spots, looks, fovs = {}, {}, {}
		for i, point in shot.points do
			spots[i], looks[i], fovs[i] = point[1], point[2], point[3] or 60
		end
		local pace, ease = even(spots), EASE[shot.ease or "fly"]
		local function pose(k, t)
			local e = ease(k)
			local x = pace(e)
			local at, target, sway = along(spots, x), along(looks, x), shot.shake or 0
			local cf = CFrame.lookAt(at, target) * CFrame.Angles(
				math.noise(t * 1.3, 1) * 0.02 * sway, math.noise(t * 1.1, 2) * 0.02 * sway,
				math.rad((shot.roll or 0) * e) + math.noise(t, 3) * 0.015 * sway)
			camera.CameraType, camera.CFrame, camera.FieldOfView = Enum.CameraType.Scriptable, cf, along(fovs, x)
			depth.Enabled = shot.focus ~= nil
			if shot.focus then
				depth.FocusDistance = if shot.focus == "look" then (target - at).Magnitude else shot.focus
				depth.InFocusRadius, depth.FarIntensity, depth.NearIntensity = shot.sharp or 8, shot.blur or 0.35, 0.5
			end
		end
		local ok, err = pcall(function()
			screen.Visible = true
			pose(0, 0)
			light(shot.look or options.look or "game", looks[#looks] - spots[#spots])
			if shot.before then
				shot.before()
			end
			player:RequestStreamAroundAsync(spots[1], 2)
			task.wait(0.5)
			screen.Visible = false
			local t, frames = 0, 0
			while t < shot.seconds * slow do
				pose(t / (shot.seconds * slow), t / slow)
				if shot.during then
					shot.during(t / (shot.seconds * slow), t / slow)
				end
				t += RunService.RenderStepped:Wait()
				frames += 1
			end
			table.insert(log, ("shot %d: %.1f s, %d fps"):format(number, shot.seconds, frames / t))
		end)
		if not ok then
			problem = `shot {number}: {err}`
			break
		end
	end
	screen.Visible = true
	task.wait(0.4)
	back(lit)
	back(undo)
	pcall(function() game:GetService("StarterGui"):SetCoreGuiEnabled(Enum.CoreGuiType.All, true) end)
	camera.CameraType, camera.CFrame, camera.FieldOfView = kind, frame, fov
	clapper:Destroy()
	local length = os.clock() - began
	return (problem and "STOPPED at " .. problem .. "\n" or "") .. table.concat(log, "\n")
		.. (if length > 28 then ("\nWARNING: %d s. Studio's video_capture stops after 30 s, the last shots are missing: film them again on their own"):format(length) else "")
end
_G.Director = Director
return "director ready"
