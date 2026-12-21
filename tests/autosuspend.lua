-- Run on a reviewed --autosuspend bundle, using the bundle root as cwd.
local now, delay, resets, charging, full, checks
local function yes() return true end
local shared = {}
local power = {
    isCharging = function()
        checks = checks + 1
        return charging
    end,
    isCharged = function() return full end,
    resetT1Timeout = function() resets = resets + 1 end,
}
package.loaded.device = {canSuspend = yes, isKindle = yes, getPowerDevice = function() return power end}
package.loaded["ui/uimanager"] = {
    getElapsedTimeSinceBoot = function() return now end,
    scheduleIn = function(_, seconds, task)
        assert(task == "tick" and delay == nil)
        delay = seconds
    end,
}
package.loaded["ui/widget/container/widgetcontainer"] = {extend = function(_, t) return t end}
package.loaded["ui/time"] = {to_number = function(x) return x end}
package.loaded.pluginshare = shared
package.loaded.logger = {dbg = function() end}
for _, name in ipairs{"optmath", "ui/network/manager", "datetime", "gettext", "ffi/util"} do
    package.loaded[name] = {}
end

local function test(folder, baseline)
    local plugin = dofile(folder .. "/koreader/plugins/autosuspend.koplugin/main.lua")
    assert(plugin.name == "autosuspend" and plugin.auto_suspend_timeout_seconds == 900)
    plugin.kindle_task = "tick"
    local function check(elapsed, idle, expected, nreset, mode)
        now = 100000
        plugin.last_action_time = now - idle
        plugin.last_t1_reset_time = now - elapsed
        plugin.auto_suspend_timeout_seconds = mode == "disabled" and -1 or 900
        shared.keepalive = mode == "keepalive"
        charging = mode == "charging" or mode == "full"
        full = mode == "full"
        delay, resets, checks = nil, 0, 0
        plugin:_schedule_kindle()
        assert(delay == expected and resets == nreset)
        assert(plugin.last_t1_reset_time == (nreset == 1 and now or now - elapsed))
        assert(checks == ((mode == "disabled" or shared.keepalive) and 0 or 1))
    end
    check(241, 901, baseline and -1 or 240, 0)
    check(240, 900, baseline and 0 or 240, 0)
    check(240.125, 960, baseline and -0.125 or 240, 0, "full")
    check(120, 950, 120, 0)
    check(240, 400, 240, 1)
    check(241, 100, 240, 1)
    check(0, 0, 240, 0)
    check(241, 950, nil, 0, "disabled")
    check(241, 950, nil, 0, "keepalive")
    check(241, 950, nil, 0, "charging")

    -- Simulate powerd ignoring the suspend request for 1,000 timer callbacks.
    plugin.last_t1_reset_time, plugin.last_action_time = 720, 0
    now, resets, checks, charging = 960, 0, 0, false
    for _ = 1, 1000 do
        delay = nil
        plugin:_schedule_kindle()
        assert(delay == (baseline and 0 or 240))
        now = now + delay
    end
    assert(checks == 1000 and resets == 0)
    print(folder, "10 cases verified, simulated elapsed seconds", now - 960)
end

test("before", true)
test("after", false)
