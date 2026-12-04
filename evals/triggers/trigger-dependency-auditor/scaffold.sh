#!/usr/bin/env bash
# SPDX-License-Identifier: MIT

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

cat > 'package.json' <<'FIXTURE'
{
  "name": "orders-service",
  "version": "2.3.0",
  "private": true,
  "description": "Small order-intake API.",
  "main": "src/index.js",
  "scripts": {
    "start": "node src/index.js",
    "test": "node --test tests/"
  },
  "dependencies": {
    "express": "^4.17.1",
    "lodash": "4.17.15",
    "axios": "*",
    "minimist": "1.2.5",
    "body-parser": "latest"
  },
  "devDependencies": {
    "mocha": "^8.0.0"
  }
}
FIXTURE

cat > 'package-lock.json' <<'FIXTURE'
{
  "name": "orders-service",
  "version": "2.3.0",
  "lockfileVersion": 3,
  "requires": true,
  "packages": {
    "": {
      "name": "orders-service",
      "version": "2.3.0",
      "dependencies": {
        "axios": "*",
        "body-parser": "latest",
        "express": "^4.17.1",
        "lodash": "4.17.15",
        "minimist": "1.2.5"
      },
      "devDependencies": {
        "mocha": "^8.0.0"
      }
    },
    "node_modules/axios": {
      "version": "0.21.0",
      "resolved": "https://registry.npmjs.org/axios/-/axios-0.21.0.tgz",
      "dependencies": { "follow-redirects": "^1.10.0" }
    },
    "node_modules/follow-redirects": {
      "version": "1.13.0",
      "resolved": "https://registry.npmjs.org/follow-redirects/-/follow-redirects-1.13.0.tgz"
    },
    "node_modules/body-parser": {
      "version": "1.19.0",
      "resolved": "https://registry.npmjs.org/body-parser/-/body-parser-1.19.0.tgz",
      "dependencies": { "debug": "2.6.9", "qs": "6.7.0" }
    },
    "node_modules/express": {
      "version": "4.17.1",
      "resolved": "https://registry.npmjs.org/express/-/express-4.17.1.tgz",
      "dependencies": { "body-parser": "1.19.0", "debug": "2.6.9", "qs": "6.7.0" }
    },
    "node_modules/debug": {
      "version": "2.6.9",
      "resolved": "https://registry.npmjs.org/debug/-/debug-2.6.9.tgz",
      "dependencies": { "ms": "2.0.0" }
    },
    "node_modules/ms": {
      "version": "2.0.0",
      "resolved": "https://registry.npmjs.org/ms/-/ms-2.0.0.tgz"
    },
    "node_modules/qs": {
      "version": "6.7.0",
      "resolved": "https://registry.npmjs.org/qs/-/qs-6.7.0.tgz"
    },
    "node_modules/lodash": {
      "version": "4.17.15",
      "resolved": "https://registry.npmjs.org/lodash/-/lodash-4.17.15.tgz"
    },
    "node_modules/minimist": {
      "version": "1.2.5",
      "resolved": "https://registry.npmjs.org/minimist/-/minimist-1.2.5.tgz"
    },
    "node_modules/mocha": {
      "version": "8.0.1",
      "resolved": "https://registry.npmjs.org/mocha/-/mocha-8.0.1.tgz",
      "dev": true,
      "dependencies": { "debug": "4.1.1", "minimist": "0.0.8" }
    },
    "node_modules/mocha/node_modules/debug": {
      "version": "4.1.1",
      "resolved": "https://registry.npmjs.org/debug/-/debug-4.1.1.tgz",
      "dev": true,
      "dependencies": { "ms": "2.1.1" }
    },
    "node_modules/mocha/node_modules/ms": {
      "version": "2.1.1",
      "resolved": "https://registry.npmjs.org/ms/-/ms-2.1.1.tgz",
      "dev": true
    },
    "node_modules/mocha/node_modules/minimist": {
      "version": "0.0.8",
      "resolved": "https://registry.npmjs.org/minimist/-/minimist-0.0.8.tgz",
      "dev": true
    }
  }
}
FIXTURE

mkdir -p 'src'
cat > 'src/index.js' <<'FIXTURE'
const express = require('express');
const bodyParser = require('body-parser');
const _ = require('lodash');
const argv = require('minimist')(process.argv.slice(2));
const { notifyWarehouse } = require('./warehouse');

const app = express();
app.use(bodyParser.json());

app.post('/orders', async (req, res) => {
  const order = _.merge({}, { status: 'new' }, req.body);
  await notifyWarehouse(order);
  res.status(201).json(order);
});

app.listen(argv.port || 3000);
FIXTURE

cat > 'src/warehouse.js' <<'FIXTURE'
const axios = require('axios');

async function notifyWarehouse(order) {
  return axios.post('http://warehouse.internal/api/orders', order);
}

module.exports = { notifyWarehouse };
FIXTURE

mkdir -p 'tests'
cat > 'tests/warehouse.test.js' <<'FIXTURE'
const test = require('node:test');
const assert = require('node:assert');
const { notifyWarehouse } = require('../src/warehouse');

test('exports notifyWarehouse', () => {
  assert.strictEqual(typeof notifyWarehouse, 'function');
});
FIXTURE
