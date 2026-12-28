-- Page index of the paper. Terms and search patterns are in index-terms.csv.
-- Every term is marked where it is explained (bold page number) and in the
-- sections that use it most, at most LIMIT of them.
local LIMIT = 7
local terms = {}

local function read_terms()
  local folder = pandoc.path.directory(PANDOC_SCRIPT_FILE)
  local file = assert(io.open(pandoc.path.join({ folder, "index-terms.csv" })))
  for line in file:lines() do
    local entry, sortkey, patterns = line:match("^([^;]*);([^;]*);([^;]*)$")
    if entry and entry ~= "entry" then
      local list = {}
      for p in patterns:gmatch("[^|]+") do list[#list + 1] = p:lower() end
      terms[#terms + 1] = { entry = entry, key = sortkey, patterns = list, count = {} }
    end
  end
  file:close()
end

local function find(text, pattern)
  local from = 1
  while true do
    local i, j = text:find(pattern, from, true)
    if not i then return nil end
    local before, after = text:sub(i - 1, i - 1), text:sub(j + 1, j + 1)
    if (i == 1 or not before:match("[A-Za-z]")) and not after:match("[A-Za-z]") then return i end
    from = i + 1
  end
end

local function first(text, term)
  local best
  for _, p in ipairs(term.patterns) do
    local i = find(text, p)
    if i and (not best or i < best) then best = i end
  end
  return best
end

local function command(term, bold)
  local key = term.key ~= "" and (term.key .. "@") or ""
  return pandoc.RawInline("latex", "\\index{" .. key .. term.entry .. (bold and "|textbf" or "") .. "}")
end

-- visit(paragraph, section) for running text; tables and captions are left out
local function walk(blocks, state, visit)
  for _, b in ipairs(blocks) do
    if b.t == "Header" then
      state.section = b.identifier
    elseif b.t == "Para" or b.t == "Plain" then
      visit(b, state.section)
    elseif b.t == "BulletList" or b.t == "OrderedList" then
      for _, item in ipairs(b.content) do walk(item, state, visit) end
    elseif b.t == "Div" and b.identifier ~= "refs" then
      walk(b.content, state, visit)
    end
  end
end

local function inline_text(x)
  if x.t == "Code" or x.t == "Math" or x.t == "Cite" or x.t == "RawInline" then return "" end
  return pandoc.utils.stringify(x)
end

local function block_text(inlines)
  local parts = {}
  for _, x in ipairs(inlines) do parts[#parts + 1] = inline_text(x) end
  return table.concat(parts):lower()
end

local function place(inlines, position, raw)
  local length = 0
  for i, x in ipairs(inlines) do
    local s = inline_text(x)
    if #s > 0 and length + #s >= position then
      -- In vertical mode a mark before the first word can stay on the
      -- previous page. Attach it to the first inline instead.
      table.insert(inlines, i == 1 and 2 or i, raw)
      return
    end
    length = length + #s
  end
  table.insert(inlines, raw)
end

function Pandoc(doc)
  if not FORMAT:match("latex") then return nil end
  read_terms()
  walk(doc.blocks, { section = "" }, function(b, section)
    if section == "sec-app-terms" then return end
    local text = block_text(b.content)
    for _, t in ipairs(terms) do
      if first(text, t) then t.count[section] = (t.count[section] or 0) + 1 end
    end
  end)
  for _, t in ipairs(terms) do
    local names = {}
    for name in pairs(t.count) do names[#names + 1] = name end
    table.sort(names, function(a, b)
      if t.count[a] ~= t.count[b] then return t.count[a] > t.count[b] end
      return a < b
    end)
    t.chosen = {}
    for i = 1, math.min(LIMIT, #names) do t.chosen[names[i]] = true end
  end
  walk(doc.blocks, { section = "" }, function(b, section)
    if section == "sec-app-terms" then
      local head = b.content[1]
      if head and head.t == "Strong" then
        local name = pandoc.utils.stringify(head):gsub("[.:]$", "")
        for _, t in ipairs(terms) do
          if (t.key ~= "" and t.key or t.entry) == name then
            table.insert(b.content, 2, command(t, true))
          end
        end
      end
      return
    end
    local text = block_text(b.content)
    for _, t in ipairs(terms) do
      if t.chosen[section] then
        local i = first(text, t)
        if i then
          place(b.content, i, command(t, false))
          t.chosen[section] = nil
        end
      end
    end
  end)
  return doc
end
