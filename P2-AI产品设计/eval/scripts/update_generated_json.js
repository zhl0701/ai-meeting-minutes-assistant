/**
 * Update generated_json in all 8 eval dataset files with workflow output.
 */
const fs = require('fs');
const path = require('path');

const DATASET_DIR = path.resolve(__dirname, '..', 'dataset');
const RESULTS_DIR = path.resolve(__dirname, 'results');

const SAMPLE_IDS = ['S001', 'S002', 'S003', 'S004', 'S005', 'S006', 'S007', 'S008'];

function main() {
  for (const sid of SAMPLE_IDS) {
    const filepath = path.join(DATASET_DIR, `${sid}.json`);
    const resultPath = path.join(RESULTS_DIR, `${sid}_gen.json`);

    console.log(`Updating ${sid}...`);

    // Read result JSON
    const newGen = JSON.parse(fs.readFileSync(resultPath, 'utf-8'));

    // Read current dataset file
    const data = JSON.parse(fs.readFileSync(filepath, 'utf-8'));

    // Update generated_json
    data.generated_json = newGen;

    // Write back
    fs.writeFileSync(filepath, JSON.stringify(data, null, 2) + '\n', 'utf-8');

    console.log(`  Done.`);
  }

  console.log('\nAll 8 samples updated successfully!');
}

main();
