// Takes the user guide screenshots from a running local Lab Mango with sample data.
//   node capture.mjs [--out DIR] [name ...]        see README.md in this folder
import { createRequire } from 'node:module';
import { mkdirSync } from 'node:fs';

const { chromium } = createRequire(import.meta.url)('playwright');
const args = process.argv.slice(2);
const outAt = args.indexOf('--out');
const OUT = outAt >= 0 ? args.splice(outAt, 2)[1] : 'shots';
const LOGIN_URL = process.env.LOGIN_URL ?? 'http://localhost:4174'; // a build without the stub sign-in buttons
mkdirSync(OUT, { recursive: true });

const button = (page, name) => page.getByRole('button', { name }).first();
const dialog = (page) => page.locator('[role=dialog]:visible').last();

async function pick(page, field, text) {
  await dialog(page).getByLabel(field).first().click();
  await page.getByRole('option', { name: text }).first().click();
}
async function fillBooking(page) {
  await button(page, 'New booking').click();
  await page.waitForTimeout(1200);
  await pick(page, 'Project', 'Radar ECU');
  await page.waitForTimeout(1200);
}
async function scheduleDowntime(page) {
  await page.getByText('HIL Bench 2').first().click();
  await page.getByRole('tab', { name: 'Downtime' }).click();
  await button(page, 'Schedule downtime').click();
}
async function resumeAudit(page) {
  await page.locator('.lm-ui-select', { hasText: 'Resume open' }).first().click();
  await page.getByText('December stocktake').first().click();
}

// [name, persona, path, { act, clip: 'page' | 'main' | 'header' | 'menu' | 'dialog' | {x,y,width,height}, crop, height, wait }]
const SHOTS = [
  ['sign-in', null, '/login', { clip: { x: 400, y: 75, width: 480, height: 470 }, height: 620 }],
  ['welcome', 'ella', '/dashboard', { clip: 'dialog' }],
  ['header', 'alice', '/dashboard', { clip: 'header' }],
  ['menu-lab-member', 'alice', '/dashboard', { clip: 'menu', height: 620 }],
  ['dashboard', 'alice', '/dashboard', { height: 860 }],
  ['dashboard-3d', 'alice', '/dashboard/3d', { wait: 7000, height: 760, act: async (p) => { await button(p, 'Hide panel').click(); await p.getByRole('button', { name: 'Panel', exact: true }).click(); await p.waitForTimeout(3000); } }],
  ['booking-calendar', 'alice', '/booking-calendar?bench_ids=1', { height: 860 }],
  ['booking-form', 'alice', '/booking-calendar?bench_ids=1', { act: fillBooking, clip: 'dialog', height: 1000 }],
  ['my-bookings', 'alice', '/my-bookings', { clip: 'main' }],
  ['slot-alerts', 'alice', '/my-bookings', { act: (p) => button(p, 'Slot alerts').click(), clip: 'dialog', height: 420 }],
  ['leaderboard', 'alice', '/leaderboard', { clip: 'main', height: 1056 }],
  ['service-desk', 'alice', '/service-desk', { clip: 'main' }],
  ['new-ticket', 'alice', '/service-desk', { act: (p) => button(p, 'New ticket').click(), clip: 'dialog', height: 1000 }],
  ['ticket-requester', 'alice', '/service-desk', { act: (p) => p.getByText('HIL Bench 1: CAN interface').first().click(), clip: 'main', height: 1100 }],
  ['five-s-fix', 'alice', '/five-s/fixes', { clip: 'main', height: 700 }],
  ['approve-bookings', 'carol', '/my-bookings', { act: (p) => p.getByRole('switch').first().click(), clip: 'main' }],
  ['keys', 'carol', '/keys', { height: 900 }],
  ['mapping', 'carol', '/spaces/mapping', { wait: 2500, clip: 'main', height: 900 }],
  ['bench-summary', 'carol', '/spaces/bench', { act: (p) => p.getByText('HIL Bench 2').first().click(), clip: 'dialog', height: 720 }],
  ['downtime', 'carol', '/spaces/bench', { act: scheduleDowntime, clip: 'dialog', height: 1000 }],
  ['equipment', 'carol', '/lab-equipment/instrument', { clip: 'main' }],
  ['equipment-details', 'carol', '/lab-equipment/instrument', { act: (p) => p.getByText('Handheld multimeter').first().click(), clip: 'dialog', height: 560 }],
  ['licenses', 'carol', '/lab-equipment/license', { clip: 'main', height: 860 }],
  ['inventory-audit', 'carol', '/audit', { act: resumeAudit, clip: 'main', height: 900 }],
  ['five-s', 'carol', '/five-s', { clip: 'main', height: 620 }],
  ['telemetry', 'carol', '/telemetry/devices', { clip: 'main', height: 700 }],
  ['thresholds', 'carol', '/telemetry/thresholds', { clip: 'main', height: 460 }],
  ['maintenance', 'olivia', '/maintenance', { clip: 'main', height: 620 }],
  ['record-service', 'olivia', '/maintenance', { act: (p) => button(p, 'Record calibration').click(), clip: 'dialog', height: 1000 }],
  ['analytics', 'olivia', '/lab-analytics', { wait: 4000, clip: 'main', height: 1000 }],
  ['monitoring', 'olivia', '/lab-monitoring', { clip: 'main', height: 860 }],
  ['requisitions', 'olivia', '/requisitions', { clip: 'main' }],
  ['requisition', 'olivia', '/requisitions', { act: (p) => p.getByText('RQN-000001').first().click(), clip: 'dialog', height: 1000 }],
  ['ticket-agent', 'carol', '/service-desk', { act: (p) => p.getByText('HIL Bench 1: CAN interface').first().click(), clip: 'main', height: 1100 }],
  ['approve-requisition', 'paul', '/requisitions', { act: (p) => p.getByText('RQN-000002').first().click(), clip: 'dialog', crop: 640, height: 1000 }],
  ['excel-import', 'adam', '/spaces/bench', { act: (p) => button(p, /Excel import/).click(), clip: 'dialog', height: 1000 }],
  ['device-profile', 'adam', '/telemetry/profiles', { act: (p) => p.getByText('Three-phase meter').first().click(), clip: 'dialog', height: 500 }],
  ['five-s-checklist', 'adam', '/five-s/checklists', { act: (p) => p.getByText('Embedded lab 5S').first().click(), clip: 'main', height: 760 }],
  ['five-s-schedules', 'adam', '/five-s/schedules', { clip: 'main', height: 540 }],
  ['receiving', 'sam', '/receiving', { clip: 'main' }],
  ['receive-goods', 'sam', '/receiving', { act: (p) => p.locator('tbody tr').filter({ hasText: 'Nucleo' }).getByRole('button', { name: 'Receive' }).click(), clip: 'dialog', height: 1000 }],
  ['expenses', 'fiona', '/expenses', { clip: 'main' }],
  ['finance-report', 'fiona', '/finance-report', { wait: 4000, clip: 'main', height: 1000 }],
];

async function settle(page) {
  await page.waitForLoadState('networkidle', { timeout: 5000 }).catch(() => {});
  await page.waitForFunction(() => !document.querySelector('[data-slot=skeleton],[class*=skeleton i],[aria-busy=true],[class*=animate-spin]'), null, { timeout: 12000 })
    .catch(() => console.log('  still loading:', page.url()));
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(700);
}

async function shoot(page, base, [name, , path, { act, clip = 'page', crop, height = 800, wait = 0 }]) {
  await page.setViewportSize({ width: 1280, height });
  await page.goto(base + path);
  await settle(page);
  await page.waitForTimeout(wait);
  if (act) { await act(page); await settle(page); }
  await page.mouse.move(1279, 0);
  const file = { path: `${OUT}/${name}.png`, animations: 'disabled' };
  if (clip === 'dialog') {
    const box = await dialog(page).boundingBox();
    return page.screenshot({ ...file, clip: { ...box, height: Math.min(box.height, crop ?? height) } });
  }
  if (typeof clip === 'object') return page.screenshot({ ...file, clip });
  const [left, top] = [256, 56]; // the menu and the header
  if (clip === 'main') return page.screenshot({ ...file, clip: { x: left, y: top, width: 1280 - left, height: height - top } });
  if (clip === 'header') return page.screenshot({ ...file, clip: { x: 1280 - 460, y: 0, width: 460, height: top } });
  if (clip === 'menu') return page.screenshot({ ...file, clip: { x: 0, y: top, width: left, height: height - top } });
  return page.screenshot(file);
}

const wanted = SHOTS.filter(([name]) => !args.length || args.includes(name));
const browser = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'] });
let failed = 0;
await Promise.all([...new Set(wanted.map((s) => s[1]))].map(async (persona) => {
  const context = await browser.newContext({ deviceScaleFactor: 2, timezoneId: 'Asia/Ho_Chi_Minh', locale: 'en-GB', reducedMotion: 'reduce', viewport: { width: 1280, height: 800 } });
  await context.addInitScript(() => { localStorage.setItem('labmango:theme', 'light'); localStorage.setItem('labmango:season', 'off'); });
  const page = await context.newPage();
  page.setDefaultTimeout(12000);
  const base = persona ? `http://${persona}.localhost:3000` : LOGIN_URL;
  if (persona) {
    await page.goto(`${base}/login`);
    await page.getByText(`stub.${persona}`, { exact: true }).first().click();
    await page.waitForURL((u) => !u.pathname.includes('login'), { timeout: 20000 });
  }
  for (const shot of wanted.filter((s) => s[1] === persona)) {
    try { await shoot(page, base, shot); } catch (e) {
      failed += 1;
      console.log('FAIL', shot[0], e.message.split('\n').slice(0, 4).join(' | '));
      await page.screenshot({ path: `${OUT}/FAILED-${shot[0]}.png` }).catch(() => {});
    }
  }
  await context.close();
}));
await browser.close();
console.log(`${wanted.length - failed} of ${wanted.length} screenshots in ${OUT}`);
process.exitCode = failed ? 1 : 0;
