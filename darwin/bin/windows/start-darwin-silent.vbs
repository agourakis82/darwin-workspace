' Script VBS para iniciar DARWIN sem mostrar janela de terminal
' Ideal para colocar no Startup do Windows

Set WshShell = CreateObject("WScript.Shell")

' Caminho do script BAT
' AJUSTE o caminho para onde você salvou o script
batFile = "C:\Users\" & CreateObject("WScript.Network").UserName & "\AppData\Local\darwin\start-darwin-all.bat"

' Verificar se arquivo existe, senão usa caminho alternativo
Set fso = CreateObject("Scripting.FileSystemObject")
If Not fso.FileExists(batFile) Then
    batFile = "\\wsl$\Ubuntu\home\agourakis82\workspace\kec-biomaterials-scaffolds\darwin\start-darwin-all.bat"
End If

' Executar script BAT sem mostrar janela (0 = oculto, False = não esperar)
WshShell.Run """" & batFile & """", 0, False

Set WshShell = Nothing
Set fso = Nothing

' Criar arquivo de log indicando que iniciou
Set fso = CreateObject("Scripting.FileSystemObject")
Set logFile = fso.CreateTextFile("C:\Users\" & CreateObject("WScript.Network").UserName & "\AppData\Local\darwin\startup.log", True)
logFile.WriteLine Now() & " - DARWIN Auto-Start initiated"
logFile.Close
