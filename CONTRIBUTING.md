**Guía de contribución**

**Flujo de trabajo (Git)**

1. `main` siempre debe funcionar. No se hace push directo: todo entra por **Pull Request** con al menos 1 revisión de otro integrante.
2. Una rama por tarea: `feat/nombre-corto`, `fix/nombre-corto`, `docs/nombre-corto`.
3. Commits pequeños y descriptivos en imperativo: `feat: agrega ajuste de stock`, `fix: valida precio cero`, `test: cubre rollback de ventas`.
4. Antes de abrir el PR: `python -m unittest discover -s tests`.

**Convenciones**

- La lógica va en `app/` (sin imports de Streamlit); la UI solo llama a los servicios.
- Toda entrada de usuario se valida en `app/validators.py` y los errores de dominio usan `app/exceptions.py`.
- Funciones con docstring y type hints; cada función nueva trae su prueba.
