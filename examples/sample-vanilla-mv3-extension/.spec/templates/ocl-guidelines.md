# Guía de Contratos OCL Heurísticos — extension-spec

Aplica expresiones OCL (Object Constraint Language) ligeras en reglas de negocio `[BR-XX]` dentro de `UC-*.md` siempre que existan cálculos, límites de cuota, transiciones de estado o restricciones multi-campo.

## Formato Estándar

- `context NombreEntidad_o_UseCase`
- `inv:` invariante que debe cumplirse antes y después de la operación.
- `pre:` precondición exigible sobre los datos de entrada o estado previo en `chrome.storage`.
- `post:` postcondición verificable sobre el resultado o estado persistido (usando `@pre` para comparar contra el valor previo).

## Ejemplo en Extensiones Web

```ocl
context UC_CLIP_001::saveSnippet(item)
pre:  item.content.size() > 0 and item.originUrl.startsWith('https://')
post: storage.local.snippets->includes(item) and
      storage.local.snippets->size() = storage.local.snippets@pre->size() + 1
inv:  storage.local.bytesInUse <= QUOTA_LIMIT_BYTES
```
