# Etapa 16 · DISCOVERY08 · ACCEPTED_EXPECTED_RED_RECONSTRUCTED

SHA probado `a8f165eaff42b245bf9ba2ed5f939b92c6896e4b`. [Ejecución 48988809580](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988809580), intento 1, [trabajo 150678395393](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988809580/job/150678395393). [Artefacto 16622950809](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988809580/artifacts/16622950809), 110964 bytes, SHA-256 `9ce1be046f5fd6307a35f01540c5e40e647f0397df4fc33e248488c131b399d7`.

La ejecución y los tres trabajos terminaron con éxito, incluidos verificación 150678355747 y semántica 150678356288 (111/111). Se contrastaron SHA, registros, digest de carga y archivo descargado, identidad, CRC 68/68, manifiesto 67/67 y 29 comandos con código cero y stderr vacío. Se retiró la sonda recuperando el blob 7da1cc7dadc220440c128c67f3a576a51467be28. Matriz previa 56+56 y regresiones del mismo motor preservadas.

Se confirmó la causa de la divergencia. El primer orden lexicográfico tiene rango cero. Pasar directamente un ordinal de base uno a la función reconstruida adelanta una posición en 738 casos y excede su dominio en tres. Los tres rechazos se verificaron antes de llamar a la rutina. Las 741 permutaciones de la ruta actual coincidieron con la enumeración independiente. Se reinterpretaron los 25 grupos de stdout, incluidos los seis centinelas por grupo. El fallo se atribuye a la reconstrucción aislada. El motor actual ya normaliza correctamente el resultado. La etapa 17 debe formalizar la cadena prescrita y conservar el legado de base cero.

B09 independiente. Sin cambios en main, fusión ni publicación.
