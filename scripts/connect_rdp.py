"""
Script pequeño para conectar a un host RDP usando `cmdkey` + `mstsc` en Windows.
Uso:
  - Establece las variables de entorno RDP_HOST, RDP_USER, RDP_PASS
  - Ejecuta: python scripts\connect_rdp.py

Este script guarda las credenciales con cmdkey, lanza mstsc y luego elimina las credenciales.
"""
import os
import subprocess
import time
import sys


def run(cmd):
    print('> ', cmd)
    return subprocess.run(cmd, shell=True)


def main():
    host = os.getenv('RDP_HOST')
    user = os.getenv('RDP_USER')
    pwd = os.getenv('RDP_PASS')
    wait_for_exit = os.getenv('RDP_WAIT_FOR_EXIT', 'true').lower() in ('1', 'true', 'yes')

    if not host or not user or not pwd:
        print('Por favor exporta RDP_HOST, RDP_USER y RDP_PASS como variables de entorno antes de ejecutar.')
        sys.exit(1)

    target = f'TERMSRV/{host}'

    try:
        # Guardar credencial
        run(f'cmdkey /generic:{target} /user:{user} /pass:{pwd}')
        # Ejecutar mstsc
        p = subprocess.Popen(['mstsc', '/v:' + host])
        print('mstsc lanzado, PID:', p.pid)

        if wait_for_exit:
            print('Esperando a que se cierre mstsc... (Ctrl+C para forzar)')
            p.wait()
        else:
            print('No se espera al cierre de mstsc (RDP está en segundo plano).')

    finally:
        # Eliminar credencial guardada
        run(f'cmdkey /delete:{target}')
        print('Credencial eliminada (si existía).')


if __name__ == '__main__':
    main()
