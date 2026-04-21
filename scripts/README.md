Uso rápido del script connect_rdp.py

1. Exporta variables en PowerShell:

$env:RDP_HOST='10.235.2.54'
$env:RDP_USER='ECOPETROL\\usuario'
$env:RDP_PASS='TuPasswordSegura'

2. Ejecuta:

python scripts\connect_rdp.py

3. El script guardará las credenciales temporalmente usando cmdkey, abrirá mstsc y al cerrar eliminará las credenciales.

Notas:
- Requiere Windows.
- No guarda la contraseña en texto plano en el repo; se usa la memoria del sistema de credenciales de Windows.
