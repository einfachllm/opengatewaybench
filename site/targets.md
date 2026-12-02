---
title: Gateways
---

<script setup>
import targetDoc from './public/data/targets.json'

const targets = targetDoc.targets || {}
</script>

# Gateways

Which controls each measured build offers. A capability map, not a scoreboard.
Click a gateway below the table for version, license and setup notes.

<FunctionMatrix :targets="targets" />

::: tip Found a mistake?
Capabilities come from each target's `NOTES.md` in the
[repository](https://github.com/einfachllm/opengatewaybench/tree/main/targets).
Corrections are welcome as a pull request.
:::
