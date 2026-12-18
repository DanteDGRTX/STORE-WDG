@echo off
setlocal
pushd "%~dp0"

if not exist ".venv\Scripts\python.exe" (
  echo No se encontro el entorno virtual .venv.
  echo Instala las dependencias siguiendo la seccion Ejecucion local del README.
  popd
  pause
  exit /b 1
)

echo Zapatillas Willyam Store
echo Abre http://127.0.0.1:8011/ en tu navegador.
echo Manten esta ventana abierta mientras usas la pagina.
echo.
".venv\Scripts\python.exe" manage.py runserver 127.0.0.1:8011
set "result=%errorlevel%"
popd
if not "%result%"=="0" (
  echo.
  echo El servidor termino con un error. Comprueba el mensaje anterior.
  pause
)
exit /b %result%
