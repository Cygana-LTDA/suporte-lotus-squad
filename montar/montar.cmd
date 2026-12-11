@echo off
rem Compila o programa do cliente e gera o instalador. Uso: montar.cmd <pasta-do-aspia> <versao> <pasta-de-saida>
setlocal
set ASPIA=%~1
set ASPIA_VERSION=%~2
set SAIDA=%~3
set TRIPLOS=%~dp0triplets

for /f "usebackq tokens=*" %%i in (`"%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe" -latest -products * -property installationPath`) do set VS=%%i
call "%VS%\VC\Auxiliary\Build\vcvars64.bat" || exit /b 1

set VCPKG_TRIPLET=x64-windows-static
set VCPKG_DEFAULT_HOST_TRIPLET=x64-windows-static
set VCPKG_OVERLAY_TRIPLETS=%TRIPLOS%
set VCPKG_INSTALLED_DIR=%ASPIA%\builds\ci\vcpkg_installed
rem A imagem do GitHub traz outro vcpkg; o Aspia usa o dele.
set VCPKG_ROOT=%ASPIA%\vcpkg4aspia

cd /d "%ASPIA%" || exit /b 1
cmake --preset ci -DCMAKE_CONFIGURATION_TYPES=Release -DVCPKG_OVERLAY_TRIPLETS="%TRIPLOS%" "-DVCPKG_INSTALL_OPTIONS=--clean-after-build" || exit /b 1
cmake --build --preset ci-release --target aspia_host aspia_credentials || exit /b 1

set ASPIA_BIN_DIR=%ASPIA%\builds\ci\Release
if not exist "%SAIDA%" mkdir "%SAIDA%"
cd /d "%ASPIA%\installer\windows" || exit /b 1
"%WIX%\bin\candle" -nologo -out "%ASPIA_BIN_DIR%\\" -arch x64 -ext WixUtilExtension -ext WixUIExtension -ext WixFirewallExtension host.wxs || exit /b 1
"%WIX%\bin\light" -nologo -sval -out "%SAIDA%\suporte-lotus-squad-%ASPIA_VERSION%.msi" -cultures:pt-br;en-us -ext WixUtilExtension -ext WixUIExtension -ext WixFirewallExtension -loc translations\host.pt-br.wxl -loc translations\host.en-us.wxl "%ASPIA_BIN_DIR%\host.wixobj" || exit /b 1
