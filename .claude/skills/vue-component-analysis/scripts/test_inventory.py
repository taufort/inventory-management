"""Tests for inventory.py. Run: python3 -m unittest discover -s <skill>/scripts"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("inventory.py")

SHARED = "\n".join(f"    const value{i} = computeSomething(items.value, {i})" for i in range(8))

COMP_A = f"""<template>
  <ul>
    <li v-for="item in items">{{{{ item.name }}}}</li>
    <li v-for="(row, index) in rows" :key="index">{{{{ row }}}}</li>
    <li v-for="x in xs" v-if="x.ok" :key="x.id">{{{{ x }}}}</li>
  </ul>
</template>

<script>
import {{ useFilters }} from '../composables/useFilters'
import Child from './Child.vue'
export default {{
  setup() {{
{SHARED}
    watch(items, () => {{}}, {{ deep: true }})
  }}
}}
</script>
"""

COMP_B = f"""<template>
  <div v-for="p in products" :key="p.sku">{{{{ p.name }}}}</div>
</template>

<script>
export default {{
  setup() {{
{SHARED}
  }}
}}
</script>
"""


class InventoryTest(unittest.TestCase):
    def run_on(self, files):
        with tempfile.TemporaryDirectory() as tmp:
            for name, text in files.items():
                Path(tmp, name).write_text(text, encoding="utf-8")
            res = subprocess.run([sys.executable, str(SCRIPT), tmp],
                                 capture_output=True, text=True, check=True)
            return res.stdout

    def test_template_leads(self):
        out = self.run_on({"A.vue": COMP_A, "B.vue": COMP_B})
        self.assertIn("A.vue:3: v-for without :key", out)
        self.assertIn("A.vue:4: index used as :key", out)
        self.assertIn("A.vue:5: v-if on the same element as v-for", out)
        self.assertIn("deep watcher", out)
        self.assertNotIn("B.vue:2", out)

    def test_imports_and_counts(self):
        out = self.run_on({"A.vue": COMP_A})
        self.assertIn("composables: useFilters", out)
        self.assertIn("child components: Child", out)
        self.assertIn("setup()", out)

    def test_script_setup_style(self):
        out = self.run_on({"C.vue": "<template><p/></template>\n<script setup>\nconst a = 1\n</script>\n"})
        self.assertIn("script setup", out)

    def test_duplicates_across_files(self):
        out = self.run_on({"A.vue": COMP_A, "B.vue": COMP_B})
        dup_section = out.split("## Duplicated blocks", 1)[1]
        self.assertIn("A.vue", dup_section)
        self.assertIn("B.vue", dup_section)

    def test_no_duplicates(self):
        out = self.run_on({"B.vue": COMP_B})
        self.assertIn("- none", out.split("## Duplicated blocks", 1)[1])

    def test_missing_path(self):
        res = subprocess.run([sys.executable, str(SCRIPT), "/no/such/path"],
                             capture_output=True, text=True)
        self.assertEqual(res.returncode, 2)


if __name__ == "__main__":
    unittest.main()
