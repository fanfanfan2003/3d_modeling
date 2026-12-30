/* Run from the checkout with gltf-validator in NODE_PATH. */
const fs = require('node:fs')
const validator = require('gltf-validator')

async function validate() {
  const summary = {}
  for (const year of ['2017', '2025']) {
    const file = 'v2/model/jiangyin-' + year + '.glb'
    const data = fs.readFileSync(file)
    const report = await validator.validateBytes(new Uint8Array(data))
    const check = report.issues
    summary[year] = {
      file, validator: report.validatorVersion, ...check,
      triangles: report.info.totalTriangleCount, materials: report.info.materialCount
    }
    if (check.numErrors || check.numWarnings) process.exitCode = 1
  }
  console.log(summary)
  fs.writeFileSync('v2/data/validation.json', JSON.stringify(summary, null, 2))
}
validate().catch(error => { console.error(error); process.exitCode = 1 })
