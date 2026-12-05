-- Keep policy, active leases and retirement markers in one Redis key.
local state = KEYS[1]
local action, generation = ARGV[1], ARGV[2]
local stored_generation = redis.call("HGET", state, "generation")

if action == "initialize" then
    if redis.call("EXISTS", state) ~= 0 then
        if stored_generation ~= generation then
            return "unavailable"
        end
        return "already_initialized"
    end
    redis.call("HSET", state, "generation", generation, "fence", "0", "limits", ARGV[3], "active", "{}")
    return "initialized"
end

if stored_generation ~= generation then
    return "unavailable"
end

if action == "set_limits" then
    redis.call("HSET", state, "limits", ARGV[3])
    return "limits_applied"
end

local claim_id = ARGV[3]
local active = cjson.decode(redis.call("HGET", state, "active"))
local retired_field = "retired:" .. claim_id
if action == "release" then
    local lease = active[claim_id]
    if not lease or lease.fence ~= ARGV[4] then
        return "not_held"
    end
    active[claim_id] = nil
    redis.call("HSET", state, retired_field, "1", "active", cjson.encode(active))
    return "released"
end

if action ~= "acquire" then
    return "invalid_action"
end

if redis.call("HEXISTS", state, retired_field) == 1 then
    return "retired_claim"
end

local request_json = ARGV[4]
local existing = active[claim_id]
if existing then
    if existing.request_json == request_json then
        return "task_active"
    end
    return "claim_conflict"
end

local limits = cjson.decode(redis.call("HGET", state, "limits"))
local request = cjson.decode(request_json)
local project_active = 0
local active_count = 0

local function child_of(candidate, parent)
    if candidate == parent then
        return true
    end
    local prefix = parent
    if string.sub(prefix, -1) ~= "/" then
        prefix = prefix .. "/"
    end
    return string.sub(candidate, 1, #prefix) == prefix
end

local function overlaps(a, b)
    return child_of(a, b) or child_of(b, a)
end

local conflicts = {}
for _, lease in pairs(active) do
    active_count = active_count + 1
    local other = cjson.decode(lease.request_json)
    if other.project_id == request.project_id then
        project_active = project_active + 1
        if other.task_id == request.task_id then
            conflicts.task_active = true
        end
    end
    if other.worktree_namespace == request.worktree_namespace and overlaps(other.worktree, request.worktree) then
        conflicts.worktree_in_use = true
    end
    if other.repository_id == request.repository_id then
        for _, path in ipairs(other.write_paths) do
            for _, new_path in ipairs(request.write_paths) do
                if overlaps(path, new_path) then
                    conflicts.write_scope_conflict = true
                end
            end
        end
    end
end

for _, reason in ipairs({ "task_active", "worktree_in_use", "write_scope_conflict" }) do
    if conflicts[reason] then
        return reason
    end
end
local project_limit = limits.projects[request.project_id]
if project_limit and project_active >= project_limit then
    return "project_capacity"
end
if limits.resources and active_count >= limits.resources then
    return "resource_capacity"
end
if active_count >= limits.agents then
    return "worker_capacity"
end

-- Fetch the fence as a string so Lua floating-point conversion cannot round it.
redis.call("HINCRBY", state, "fence", "1")
local fence = redis.call("HGET", state, "fence")
active[claim_id] = { request_json = request_json, fence = fence }
redis.call("HSET", state, "active", cjson.encode(active))
return "lease:" .. fence
