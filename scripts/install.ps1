<#
.SYNOPSIS
  openspec-superpower-team 跨平台安装脚本（Windows PowerShell）

.DESCRIPTION
  支持 4 平台：claude, cursor, codex, antigravity, all
  支持 2 作用域：project（项目级）, global（全局级）
  对已有 AGENTS.md / GEMINI.md / .codex/config.toml / .codex/README.md / openspec/project.md / openspec/config.yaml 内置 Sidecar 防覆盖保护。

.EXAMPLE
  .\scripts\install.ps1 -Platform all -Scope project -Target "D:\projects\my-app"

.EXAMPLE
  .\scripts\install.ps1 -Platform antigravity -Scope global
#>

[CmdletBinding()]
param(
  [ValidateSet("claude", "cursor", "codex", "antigravity", "all")]
  [string]$Platform = "all",

  [ValidateSet("project", "global")]
  [string]$Scope = "project",

  [string]$Target = "",

  [switch]$NoOpenSpec
)

$ErrorActionPreference = "Stop"

$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path

if ($Scope -eq "project") {
  if ([string]::IsNullOrWhiteSpace($Target)) {
    throw "项目级安装必须指定 -Target <项目目录>"
  }
  if (-not (Test-Path $Target)) {
    New-Item -ItemType Directory -Path $Target -Force | Out-Null
  }
  $Target = (Resolve-Path $Target).Path
}

function Copy-Tree {
  param(
    [string]$Source,
    [string]$Destination
  )
  New-Item -ItemType Directory -Path $Destination -Force | Out-Null
  Copy-Item -Path (Join-Path $Source "*") -Destination $Destination -Recurse -Force
}

function Copy-IfMissingOrSidecar {
  param(
    [string]$Source,
    [string]$Destination,
    [string]$Sidecar
  )
  $parent = Split-Path -Parent $Destination
  if (-not (Test-Path $parent)) {
    New-Item -ItemType Directory -Path $parent -Force | Out-Null
  }
  if (-not (Test-Path $Destination)) {
    Copy-Item -Path $Source -Destination $Destination -Force
    Write-Host "  + 已写入 $Destination"
  } elseif ((Get-FileHash -Algorithm SHA256 $Source).Hash -eq (Get-FileHash -Algorithm SHA256 $Destination).Hash) {
    Write-Host "  = $Destination 已是最新内容，跳过"
  } else {
    Copy-Item -Path $Source -Destination $Sidecar -Force
    Write-Host "  ! $Destination 已存在且内容不同，未覆盖；已另存模板至 $Sidecar"
  }
}

function Install-Claude {
  Write-Host "[Claude Code] 作用域: $Scope"
  if ($Scope -eq "project") {
    Copy-Tree (Join-Path $RepoRoot ".claude\commands") (Join-Path $Target ".claude\commands")
    Copy-Tree (Join-Path $RepoRoot ".claude\rules") (Join-Path $Target ".claude\rules")
    Copy-Tree (Join-Path $RepoRoot ".claude\skills") (Join-Path $Target ".claude\skills")
    Write-Host "  + 已安装 $(Join-Path $Target '.claude')（不修改既有 CLAUDE.md）"
  } else {
    Copy-Tree (Join-Path $RepoRoot ".claude\commands") (Join-Path $HOME ".claude\commands")
    Copy-Tree (Join-Path $RepoRoot ".claude\skills") (Join-Path $HOME ".claude\skills")
    Write-Host "  + 已安装至 $(Join-Path $HOME '.claude')"
  }
}

function Install-Cursor {
  Write-Host "[Cursor] 作用域: $Scope"
  if ($Scope -eq "project") {
    Copy-Tree (Join-Path $RepoRoot ".cursor\commands") (Join-Path $Target ".cursor\commands")
    Copy-Tree (Join-Path $RepoRoot ".cursor\rules") (Join-Path $Target ".cursor\rules")
    Copy-Tree (Join-Path $RepoRoot ".cursor\skills") (Join-Path $Target ".cursor\skills")
    Write-Host "  + 已安装 $(Join-Path $Target '.cursor')（保留既有规则文件）"
  } else {
    Write-Host "  ! Cursor 推荐项目级安装（.cursor/），已跳过全局安装。"
  }
}

function Install-Codex {
  Write-Host "[OpenAI Codex] 作用域: $Scope"
  if ($Scope -eq "project") {
    Copy-Tree (Join-Path $RepoRoot ".agents\skills") (Join-Path $Target ".agents\skills")
    Copy-Tree (Join-Path $RepoRoot ".codex\prompts") (Join-Path $Target ".codex\prompts")
    Copy-IfMissingOrSidecar `
      (Join-Path $RepoRoot ".codex\config.toml") `
      (Join-Path $Target ".codex\config.toml") `
      (Join-Path $Target ".codex\config.openspec-superpower-team.toml")
    Copy-IfMissingOrSidecar `
      (Join-Path $RepoRoot ".codex\README.md") `
      (Join-Path $Target ".codex\README.md") `
      (Join-Path $Target ".codex\README.openspec-superpower-team.md")
    Copy-IfMissingOrSidecar `
      (Join-Path $RepoRoot "AGENTS.md") `
      (Join-Path $Target "AGENTS.md") `
      (Join-Path $Target "AGENTS.openspec-superpower-team.md")
    Write-Host "  + 已安装 .agents\skills 与 .codex"
  } else {
    Copy-Tree (Join-Path $RepoRoot ".agents\skills") (Join-Path $HOME ".agents\skills")
    Copy-Tree (Join-Path $RepoRoot ".codex\prompts") (Join-Path $HOME ".codex\prompts")
    Copy-IfMissingOrSidecar `
      (Join-Path $RepoRoot "AGENTS.md") `
      (Join-Path $HOME ".codex\AGENTS.md") `
      (Join-Path $HOME ".codex\AGENTS.openspec-superpower-team.md")
    Write-Host "  + 已安装 Skills 至 $(Join-Path $HOME '.agents\skills') 及兼容 Prompts 至 $(Join-Path $HOME '.codex\prompts')"
  }
}

function Install-Antigravity {
  Write-Host "[Google Antigravity / 反重力] 作用域: $Scope"
  if ($Scope -eq "project") {
    Copy-Tree (Join-Path $RepoRoot ".agents\rules") (Join-Path $Target ".agents\rules")
    Copy-Tree (Join-Path $RepoRoot ".agents\skills") (Join-Path $Target ".agents\skills")
    Copy-IfMissingOrSidecar `
      (Join-Path $RepoRoot "GEMINI.md") `
      (Join-Path $Target "GEMINI.md") `
      (Join-Path $Target "GEMINI.openspec-superpower-team.md")
    Copy-IfMissingOrSidecar `
      (Join-Path $RepoRoot "AGENTS.md") `
      (Join-Path $Target "AGENTS.md") `
      (Join-Path $Target "AGENTS.openspec-superpower-team.md")
    Write-Host "  + 已安装 $(Join-Path $Target '.agents')（含 rules 与 skills）"
  } else {
    Copy-Tree (Join-Path $RepoRoot ".agents\skills") (Join-Path $HOME ".gemini\config\skills")
    Copy-Tree (Join-Path $RepoRoot ".agents\rules") (Join-Path $HOME ".gemini\config\rules")
    Copy-IfMissingOrSidecar `
      (Join-Path $RepoRoot "GEMINI.md") `
      (Join-Path $HOME ".gemini\config\GEMINI.md") `
      (Join-Path $HOME ".gemini\config\GEMINI.openspec-superpower-team.md")
    Write-Host "  + 已安装至 $(Join-Path $HOME '.gemini\config')（skills 与 rules）"
  }
}

switch ($Platform) {
  "claude" { Install-Claude }
  "cursor" { Install-Cursor }
  "codex" { Install-Codex }
  "antigravity" { Install-Antigravity }
  "all" {
    Install-Claude
    Install-Cursor
    Install-Codex
    Install-Antigravity
  }
}

if ($Scope -eq "project" -and -not $NoOpenSpec) {
  Copy-Tree (Join-Path $RepoRoot "openspec\templates") (Join-Path $Target "openspec\templates")
  New-Item -ItemType Directory -Path (Join-Path $Target "openspec\scripts") -Force | Out-Null
  Copy-Item -Path (Join-Path $RepoRoot "scripts\build_dashboard.py") -Destination (Join-Path $Target "openspec\scripts\build_dashboard.py") -Force
  Copy-IfMissingOrSidecar `
    (Join-Path $RepoRoot "openspec\project.md") `
    (Join-Path $Target "openspec\project.md") `
    (Join-Path $Target "openspec\project.template.md")
  Copy-IfMissingOrSidecar `
    (Join-Path $RepoRoot "openspec\config.yaml") `
    (Join-Path $Target "openspec\config.yaml") `
    (Join-Path $Target "openspec\config.template.yaml")
  Write-Host "  + 已安装 openspec\templates 与 openspec\scripts\build_dashboard.py"
}

Write-Host ""
Write-Host "安装完成！"
