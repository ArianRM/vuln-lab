# Chaski · billetera de laboratorio

> ⚠️ **Aplicación intencionalmente vulnerable.** Existe solo para probar herramientas de
> seguridad (SAST/SCA) y el agente de triage. **No la despliegues** en ningún servidor
> accesible desde la red, no uses datos reales y mantén el repositorio **privado**.
> No mueve dinero real: los saldos son ficticios y viven en un SQLite local.

Chaski simula una billetera móvil peruana: enviar plata con el número de celular, ver
movimientos, descargar constancias, importar contactos y un panel de operaciones.

## Correr en local (solo 127.0.0.1)

```powershell
py -m venv .venv
(Get-Content requirements.txt) -notmatch '^PyYAML' | Set-Content "$env:TEMP\chaski-req.txt"
.venv\Scripts\pip install -r "$env:TEMP\chaski-req.txt" PyYAML
.venv\Scripts\python run.py
```

`requirements.txt` fija `PyYAML==5.3.1` para el escaneo SCA, pero esa versión no compila en
Python ≥ 3.9 en Windows. Por eso, para correr la app en local se instala la versión actual de
PyYAML; el uso inseguro de `yaml.load` en el código sigue igual.

Abre http://127.0.0.1:5000

| Celular   | Clave | Rol   |
|-----------|-------|-------|
| 999111222 | 1234  | admin |
| 988777666 | 4321  | user  |
| 977555444 | 1111  | user  |

Las cuentas son ficticias y se crean al iniciar por primera vez (`instance/chaski.db`).

## Componentes

- `app/` – aplicación Flask (Python).
- `tools/receipt-renderer/` – microservicio Node que genera constancias HTML.
- `tests/` – pruebas con pytest.
