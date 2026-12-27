const {defineConfig, devices} = require('@playwright/test');

const baseURL = 'http://127.0.0.1:4173';
module.exports = defineConfig({
  testDir: './tests',
  webServer: {command: 'node tests/server.js', url: baseURL},
  timeout: 60000,
  workers: 2,
  use: {baseURL, actionTimeout: 5000},
  projects: [
    {name: 'iPhone', use: {...devices['iPhone 13'], browserName: 'webkit'}},
    {name: 'Android', use: {...devices['Pixel 5'], browserName: 'chromium',
      channel: 'chrome', viewport: {width: 360, height: 740}}}
  ]
});
