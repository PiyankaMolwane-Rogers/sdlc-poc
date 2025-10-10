use-node-and-code.ps1
======================

Purpose
-------
This small helper script temporarily prepends a Node installation folder to the PATH for the current process and then either launches Visual Studio Code (so the integrated terminal inherits the PATH) or opens an interactive PowerShell session.

When to use
-----------
- You downloaded Node but can't add it to system environment variables due to company restrictions.
- You want a quick way to open VS Code with node available in the integrated terminal.

Examples
--------

1) Launch VS Code (replace path with your node folder):

```powershell
.\use-node-and-code.ps1 -NodeDir "C:\Users\Molwane.Priyanka\local\node-v22.19.0"
```

2) Open an interactive PowerShell with Node available:

```powershell
.\use-node-and-code.ps1 -NodeDir "C:\Users\Molwane.Priyanka\local\node-v22.19.0" -OpenShell
```

3) If `code` command isn't on PATH, launch a specific Code.exe:

```powershell
.\use-node-and-code.ps1 -NodeDir "C:\Users\Molwane.Priyanka\local\node-v22.19.0" -CodeExePath "C:\Users\Molwane.Priyanka\AppData\Local\Programs\Microsoft VS Code\Code.exe"
```

Notes
-----
- This does not alter machine-wide environment variables. The PATH change is local to the PowerShell process (and child processes).
- If company execution policies block running scripts, you can instead run the single-line `$env:Path = 'C:\path\to\node;'+$env:Path; code .` in an interactive PowerShell.
