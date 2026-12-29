const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const {describe, install, trackCalculator} = require('../assets/affiliate-tracking.js');
const context = {window: {}};
vm.runInNewContext(fs.readFileSync(path.join(__dirname, '../assets/affiliate-config.js'), 'utf8'), context);
const partners = Array.from(context.window.SalderingsAffiliatePartners);
const awin = 'https://www.awin1.com/cread.php?awinmid=68288&awinaffid=2848379&clickref=contracten__keuze-zonnepanelen&ued=https%3A%2F%2Fwww.energiekiezer.nl%2F%3Femail%3Dprivate';
const daisy = 'https://jf79.net/c/?si=16978&li=1731992&wi=419918&ws=contracten__dynamisch-frank&dl=';
const first = describe(awin, partners);
assert.equal(first.affiliate_partner, 'EnergieKiezer');
assert.equal(first.affiliate_network, 'awin');
assert.equal(first.link_domain, 'energiekiezer.nl');
assert.equal(first.link_id, 'contracten__keuze-zonnepanelen');
assert.equal(first.affiliate_placement, 'keuze-zonnepanelen');
assert.ok(!JSON.stringify(first).includes('private'));
assert.equal(describe(daisy, partners).affiliate_partner, 'Frank Energie');
assert.equal(describe('https://partner.homewizard.com/c/?si=18407&wi=419918&ws=batterij__tabel', partners).affiliate_partner, 'HomeWizard');
assert.equal(describe('https://glp8.net/c/?si=20779&wi=419918&ws=batterij__tabel', partners).affiliate_partner, 'Zendure');
assert.equal(describe(awin.replace('2848379', '999'), partners), null);
assert.equal(describe(awin.replace('www.awin1.com/', 'www.awin1.com.evil.test/'), partners), null);
assert.equal(describe(awin.replace('https:', 'http:'), partners), null);
assert.equal(describe('https://www.rvo.nl/', partners), null);
assert.equal(describe('mailto:info@example.com', partners), null);
assert.equal(describe(awin.replace('contracten__keuze-zonnepanelen', 'email%40example.com'), partners).link_id, 'unlabelled');

const callbacks = {};
const calls = [];
const doc = {addEventListener: (type, fn) => { assert.ok(!callbacks[type]); callbacks[type] = fn; }};
const win = {location: {hostname: 'salderingsupdate.nl'}, gtag: (...args) => calls.push(args)};
install(win, doc, partners);
install(win, doc, partners);
const anchor = {href: awin};
const target = {closest: selector => { assert.equal(selector, 'a[href]'); return anchor; }};
const click = {type: 'click', button: 0, isTrusted: true, target};
callbacks.click(click);
assert.equal(calls.length, 1);
assert.equal(calls[0][1], 'affiliate_click');
callbacks.click({...click, isTrusted: false});
callbacks.click({...click, defaultPrevented: true});
callbacks.click({...click, button: 2});
callbacks.auxclick({...click, type: 'auxclick', button: 2});
assert.equal(calls.length, 1);
callbacks.auxclick({...click, type: 'auxclick', button: 1});
assert.equal(calls.length, 2);
anchor.href = daisy; // Also covers dynamically replaced calculator links.
callbacks.click(click);
assert.equal(calls[2][2].affiliate_partner, 'Frank Energie');
win.gtag = undefined;
assert.doesNotThrow(() => callbacks.click(click));
win.gtag = () => { throw new Error('Blocked analytics'); };
assert.doesNotThrow(() => callbacks.click(click));
for (const host of ['localhost', 'deploy-preview-7--example.netlify.app']) {
  install({location: {hostname: host}}, {addEventListener: () => assert.fail('Preview must not track')}, partners);
  assert.equal(trackCalculator({location: {hostname: host}, gtag: () => assert.fail('Preview calculator must not track')}, 'home'), false);
}
const uses = [];
const calculatorWin = {location: {hostname: 'salderingsupdate.nl'}, gtag: (...args) => uses.push(args)};
assert.equal(trackCalculator(calculatorWin, 'home'), true);
assert.equal(trackCalculator(calculatorWin, 'home'), false);
assert.equal(trackCalculator(calculatorWin, 'impact-detail'), true);
assert.equal(uses.length, 2);
assert.deepEqual(uses[0], ['event', 'calculator_used', {calculator_name: 'home'}]);
assert.equal(trackCalculator(calculatorWin, 'flevoland'), true);
assert.equal(trackCalculator(calculatorWin, 'flevoland'), false);
assert.deepEqual(uses.at(-1), ['event', 'calculator_used', {calculator_name: 'flevoland'}]);
assert.equal(trackCalculator(calculatorWin, 'arbitrary-private-input'), false);
assert.equal(trackCalculator({location: {hostname: 'salderingsupdate.nl'}}, 'home'), false);
assert.equal(trackCalculator({location: {hostname: 'salderingsupdate.nl'}, gtag: () => { throw new Error('blocked'); }}, 'home'), false);
// Local simulation only. Never fetch the partner URLs.
const root = path.join(__dirname, '..');
const pages = [root, path.join(root, 'articles')].flatMap(dir =>
  fs.readdirSync(dir).filter(f=>f.endsWith('.html')).map(f=>path.join(dir, f)));
const timers = [];
const refs = new Map();
win.setTimeout = fn=>timers.push(fn);
win.gtag = (...args)=>calls.push(args);
anchor.relList = {contains:token=>token==='sponsored'};
anchor.getAttribute = key=>anchor[key];
anchor.setAttribute = (key, value)=>{anchor[key]=value;};
let total = 0;
for (const file of pages) {
  const html = fs.readFileSync(file, 'utf8');
  for (const [tag] of html.matchAll(/<a\s[^>]*>/gi)) {
    const href = tag.match(/href="([^"]+)"/)?.[1].replace(/&amp;/g, '&');
    if (!href || !/[?&](awinaffid|wi)=/.test(href)) continue;
    assert.match(tag, /rel="[^"]*sponsored/);
    const data = describe(href, partners);
    assert.ok(data, path.basename(file));
    anchor.href = href;
    const callsBefore = calls.length;
    callbacks.click({...click, isTrusted:false});
    callbacks.click({...click, defaultPrevented:true});
    assert.equal(anchor.href, href);
    assert.equal(timers.length, 0);
    callbacks.click(click);
    assert.equal(calls.length, callsBefore + 1);
    assert.equal(calls.at(-1)[2].link_id, data.link_id);
    const key = data.affiliate_network === 'awin' ? 'clickref' : 'ws';
    const ref = new URL(anchor.href).searchParams.get(key);
    assert.match(ref, /^ui-[a-zA-Z0-9._-]+$/);
    assert.ok(ref.length <= (key === 'clickref' ? 50 : 100));
    assert.equal(anchor.href.replace(key + '=' + ref, key + '=' + data.link_id), href);
    const unique = [key, data.affiliate_campaign, ref].join(':');
    assert.ok(!refs.has(unique) || refs.get(unique) === data.link_id, unique);
    refs.set(unique, data.link_id);
    timers.shift()();
    assert.equal(anchor.href, href);
    total++;
  }
}
assert.ok(total > 0);
anchor.href = "#energievergelijker";
const beforeTool = calls.length;
callbacks.click({...click, isTrusted:false});
callbacks.click({...click, defaultPrevented:true});
assert.equal(calls.length, beforeTool);
callbacks.click(click);
assert.deepEqual(calls.at(-1), ["event", "energy_tool_open"]);
assert.equal(calls.length, beforeTool + 1);
assert.equal(anchor.href, "#energievergelijker");
anchor.href = '#tijdelijke-batterijprijzen';
callbacks.click(click);
assert.deepEqual(calls.at(-1), ['event', 'battery_compare_open']);
assert.equal(timers.length, 0);
win.gtag = undefined;
anchor.href = daisy;
callbacks.auxclick({...click, type:'auxclick', button:1});
assert.ok(anchor.href.includes('&ws=ui-contracten__dynamisch-frank'));
anchor.href = awin;
timers.shift()();
assert.equal(anchor.href, awin, 'Do not undo a later calculator update');
console.log(total + ' affiliate links checked offline, including privacy, attribution and native navigation.');

win.gtag = (...args) => calls.push(args);
const routes = [];
const bolIds = new Set();
for (const file of pages) {
  win.location.pathname = path.basename(file) === "index.html" ? "/" : "/" + path.basename(file, ".html");
  for (const [tag] of fs.readFileSync(file, "utf8").matchAll(/<a\s[^>]*>/gi)) {
    const href = tag.match(/href="([^"]+)"/)?.[1].replace(/&amp;/g, "&");
    const route = tag.match(/data-contract-route="([^"]+)"/)?.[1];
    const menu = win.location.pathname === "/" && href === "/contracten" && !route;
    if (!menu && !route && !href?.startsWith("https://partner.bol.com/")) continue;
    anchor.href = href;
    anchor["data-contract-route"] = route;
    const before = calls.length;
    callbacks.click({...click, isTrusted:false});
    callbacks.click({...click, defaultPrevented:true});
    callbacks.click(click);
    assert.equal(calls.length, before + 1);
    assert.equal(anchor.href, href);
    assert.equal(timers.length, 0);
    if (menu || route) {
      assert.deepEqual(calls.at(-1), ["event", "contract_open_" + (route || "menu")]);
      routes.push(route || "menu");
      anchor.href = "https://example.org/contracten";
      callbacks.click(click);
      assert.equal(calls.length, before + 1);
    } else {
      const [,event,data] = calls.at(-1);
      assert.equal(event, "affiliate_click");
      assert.equal(data.affiliate_network, "bol");
      assert.ok(!JSON.stringify(data).includes("searchtext"));
      bolIds.add(data.link_id);
      const page = win.location.pathname;
      assert.deepEqual(describe(href, partners, page + ".html"), data);
      assert.equal(describe(href, partners, "/unknown"), null);
      for (const fake of [href.replace("1514604","111"),href.replace("name=","name=private"),href.replace("www.bol.com","example.com")]) {
        assert.equal(describe(fake, partners, page), null);
      }
    }
  }
}
assert.deepEqual(routes.sort(), ["calculation","example","hero","menu","result","subsidy"]);
assert.equal(bolIds.size,5);
assert.equal(trackCalculator(calculatorWin,"jaarprijs"),true);
assert.equal(trackCalculator(calculatorWin,"jaarprijs"),false);
console.log("Six contract links and five bol links verified offline.");
