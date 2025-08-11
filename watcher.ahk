; ==============================================================================
; WATCHER SCRIPT - v0.5 (FOR AUTOHOTKEY v2.0)
;
; This version adds a 'pause' command to the command prompt execution.
; This keeps the window open after the devbot script finishes,
; allowing the user to read the output messages.
; ==============================================================================

; --- Configuration ---
FileToWatch := A_ScriptDir . "\prompt.txt"
DevBotPath := '"' . A_ScriptDir . '\devbot.py"'
; --- MODIFIED AND CORRECTED ---
; We will build a longer command that includes '&& pause'
; The '&&' means "run the next command only if the first one succeeds".
ScriptToRun := 'python.exe ' . DevBotPath . ' && pause'

; --- Main Logic ---
SetTimer(CheckFile, 2000)
Return

CheckFile()
{
    Static last_mod_time := ""
    Static has_warned := false

    if not FileExist(FileToWatch)
    {
        if not has_warned
        {
            TrayTip("DevBot Waiting", "prompt.txt not found. Please create the file to begin.", 1) 
            has_warned := true
        }
        return
    }
    
    has_warned := false
    current_mod_time := FileGetTime(FileToWatch, "M")

    if (last_mod_time == "")
    {
        last_mod_time := current_mod_time
        return
    }

    if (current_mod_time != last_mod_time)
    {
        last_mod_time := current_mod_time
        TrayTip("DevBot Activated", "Prompt change detected. Running update script...", 1)
        ; 'Run' will execute the full command we built earlier
        Run('cmd.exe /c ' . ScriptToRun)
    }
}