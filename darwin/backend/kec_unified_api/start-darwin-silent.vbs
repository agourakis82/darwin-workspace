Set WshShell = CreateObject("WScript.Shell")
' Caminho para o script .bat (ajuste se necessário)
batPath = "\\wsl.localhost\Ubuntu\home\agourakis82\workspace\kec-biomaterials-scaffolds\darwin\backend\kec_unified_api\start-darwin.bat"
' Executa o .bat de forma oculta (0 = janela oculta)
WshShell.Run batPath, 0, False
