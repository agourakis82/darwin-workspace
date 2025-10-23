' Script VBS para iniciar DARWIN no WSL sem mostrar janela do terminal
' Use este para adicionar no Startup do Windows

Set WshShell = CreateObject("WScript.Shell")

' Caminho do script BAT
batFile = "C:\Users\" & CreateObject("WScript.Network").UserName & "\AppData\Local\Packages\CanonicalGroupLimited.Ubuntu_79rhkp1fndgsc\LocalState\rootfs\home\agourakis82\workspace\kec-biomaterials-scaffolds\darwin\start-darwin-wsl.sh"

' Executar comando WSL sem mostrar janela (0 = oculto)
WshShell.Run "wsl -d Ubuntu -u agourakis82 bash /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/start-darwin-wsl.sh", 0, False

Set WshShell = Nothing
