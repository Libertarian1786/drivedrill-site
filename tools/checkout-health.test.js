// Offline: node --test tools/checkout-health.test.js. No Stripe, ad or network calls.
const { test } = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const crypto = require("node:crypto");
const read = name => fs.readFileSync(path.resolve(__dirname, "..", name), "utf8").replace(/\r\n/g, "\n");
const sdk = read("vendor/purchases-js-1.80.0.umd.js");
const script = read("plan/index.html").match(/<script id="checkout-health">([\s\S]*?)<\/script>/)[1];
const adapter = sdk.match(/function ddSignal\([\s\S]*?\n}/)[0];

test("removing the four signal adapters recovers the exact pinned 1.80.0 SDK", () => {
  const original = sdk.replace(/\n\/\* DriveDrill: expose only[\s\S]*?\n}\n/, "")
    .replace(/ddSignal\("data-dd-(?:card|wallet)","(?:error|ready|methods)",([MDRA])\)/g, "$1");
  const hash = crypto.createHash("sha1").update(`blob ${Buffer.byteLength(original)}\0`).update(original);
  assert.equal(hash.digest("hex"), "0b6da4d6c9b87ffbec581462d46937fc71fc374f");
});

test("even a failed diagnostic forwards the original event and return value", () => {
  const signal = vm.runInNewContext(`(${adapter})`, { ee: { setAttribute() { throw Error("unavailable"); } } });
  const input = { availablePaymentMethods: { applePay: true } };
  assert.equal(signal("data-dd-wallet", "methods", value => value)(input), input);
});

function checkout(options = {}) {
  const calls = [], attrs = {};
  let tick, timeout, leave, intersection;
  const card = { height: 270 }, wallet = { height: 50 };
  for (const frame of [card, wallet]) {
    frame.closest = () => frame.hidden;
    frame.getBoundingClientRect = () => ({ width: 310, height: frame.height });
  }
  const elements = {
    querySelector: selector => selector.startsWith("#payment-element") ? card : wallet,
    setAttribute: (key, value) => { attrs[key] = value; },
    getAttribute: key => attrs[key],
  };
  const signal = vm.runInNewContext(`(${adapter})`, { ee: elements });
  let submit;
  const box = { querySelector: selector => selector.includes(`"${attrs["data-dd-card"]}"`) ? elements : null,
    addEventListener(name, fn, options) {
      assert.equal(name, "submit");
      assert.equal(options.capture && options.passive, true);
      submit = fn;
    }
  };
  const fallback = { hidden: true };
  const context = {
    document: { getElementById: name => name === "checkout" ? box : fallback, hidden: false },
    location: { hostname: "drivedrill.app", search: "?utm_source=meta&utm_medium=paid&fbclid=private" },
    navigator: options, URLSearchParams, getComputedStyle: () => ({ visibility: "visible" }),
    setInterval(fn) { tick = fn; }, setTimeout(fn) { timeout = fn; },
    clearInterval() {}, clearTimeout() {}, addEventListener(_, fn) { leave = fn; }, removeEventListener() {},
    IntersectionObserver: class {
      constructor(fn) { intersection = fn; }
      observe(frame) { this.frame = frame; }
      disconnect() { intersection = null; }
    },
    fetch(url, init) {
      assert.equal(url, "https://drivedrill-web-events.fly.dev/checkout-health");
      assert.equal(init.credentials, "omit");
      assert.equal(init.referrerPolicy, "no-referrer");
      calls.push(init.body);
      return Promise.reject(new Error("offline"));
    },
  };
  context.window = context;
  vm.runInNewContext(script, context);
  signal("data-dd-card", "ready", () => {})();
  return {
    calls, fallback, card, wallet, tick, timeout, leave, submit, late: () => ({tick, timeout, leave}),
    show: ratio => intersection?.([{ intersectionRatio: ratio }]),
    methods: methods => signal("data-dd-wallet", "methods", () => {})({ availablePaymentMethods: methods }),
    error: () => signal("data-dd-wallet", "error", () => {})({ message: "private" }),
  };
}

for (const [methods, name] of [
  [{ applePay: true }, "apple"], [{ googlePay: true }, "google"],
  [{ applePay: true, googlePay: true }, "both"], [{ link: true }, "other"],
  [undefined, "none"], [{ applePay: false, googlePay: false }, "none"],
]) {
  test(`Stripe ready: ${name}, late arrival and repeated scrolling`, () => {
    const c = checkout();
    c.tick();
    assert.deepEqual(c.calls, []);
    c.methods(methods);
    c.tick();
    c.show(0.2);
    assert.deepEqual(c.calls, [`meta ready ${name}`]);
    c.show(0.6);
    c.show(1);
    c.leave();
    assert.deepEqual(c.calls, [`meta ready ${name}`, `meta visible ${name}`]);
  });
}
test("a hidden express frame, a missing readiness signal and a wallet error are not card-only", () => {
  const c = checkout();
  c.methods({ applePay: true });
  c.wallet.height = 0;
  c.tick();
  assert.deepEqual(c.calls, []);
  c.timeout();
  assert.deepEqual(c.calls, ["meta ready hidden"]);
  const other = checkout();
  other.timeout();
  assert.deepEqual(other.calls, ["meta ready unknown"]);
  const fail = checkout();
  fail.error();
  fail.tick();
  assert.deepEqual(fail.calls, ["meta ready error"]);
});
test("load failures, slow loads and early exits are distinct; respect privacy preferences", () => {
  const c = checkout();
  c.fallback.hidden = false;
  c.tick();
  assert.deepEqual(c.calls, ["meta incomplete load_error"]);
  const slow = checkout();
  slow.card.hidden = true;
  slow.timeout();
  assert.deepEqual(slow.calls, ["meta incomplete timeout"]);
  const early = checkout();
  early.card.height = 0;
  early.leave();
  assert.deepEqual(early.calls, ["meta incomplete left_early"]);
  assert.equal(checkout({ globalPrivacyControl: true }).tick, undefined);
  assert.equal(checkout({ doNotTrack: "1" }).tick, undefined);
});
test("only one genuine payment form submit and no values or ad events", () => {
  const c = checkout();
  const target = { matches: sel => sel === 'form.rc-checkout-form[data-testid="payment-form"]' };
  c.submit({isTrusted:false,target});
  c.submit({isTrusted:true,target:{matches:()=>false}});
  assert.deepEqual(c.calls,[]);
  c.submit({isTrusted:true,target});
  c.submit({isTrusted:true,target});
  assert.deepEqual(c.calls,["meta submit form"]);
  assert.equal(checkout({globalPrivacyControl:true}).submit,undefined);
  assert.equal(checkout({doNotTrack:"1"}).submit,undefined);
});
const page = read("plan/index.html");
test("checkout starts before autoplay and reuses the exact SDK preload", () => {
  const src = page.match(/<script src="([^"]*purchases-js[^"]*)"/)[1];
  assert.ok(page.includes('fetchpriority="high" href="'+src+'"'));
  for (const match of page.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g)) new Function(match[1]);
});
test("show only wallets actually available and drawn, including late updates", () => {
  const ui = page.match(/<script id="wallet-labels">([\s\S]*?)<\/script>/)[1];
  let method, height = 0, tick, resize, mounted = true;
  const frame = { getBoundingClientRect:()=>({width:300,height}), closest:()=>null };
  const host = {querySelector:()=>frame, getAttribute:()=>method};
  const a={}, g={}, box={querySelector:()=>mounted?host:null};
  const ctx = {
    document:{getElementById:id=>({checkout:box,"way-apple":a,"way-google":g})[id]},
    MutationObserver:class{constructor(f){tick=f} observe(){}},
    ResizeObserver:class{constructor(f){resize=f} observe(){} disconnect(){}},
    getComputedStyle:()=>({visibility:"visible"})
  };
  ctx.window=ctx;
  vm.runInNewContext(ui,ctx);
  function visible(){return [!a.hidden,!g.hidden]}
  method="apple"; tick(); assert.deepEqual(visible(),[false,false]);
  height=50; resize(); assert.deepEqual(visible(),[true,false]);
  for (const m of ["none","other","error","google","both"]) {
    method=m;tick();assert.deepEqual(visible(),[m==="both",m==="both"||m==="google"]);
  }
  mounted=false;tick();assert.deepEqual(visible(),[false,false]);
});

for (const result of ["ready","left","error","pending"]) {
  test("timeout keeps original denominator then reports late " + result + " once", () => {
    const c = checkout();
    c.card.height = 0;
    c.timeout();
    const late = c.late();
    late.tick();
    assert.deepEqual(c.calls, ["meta incomplete timeout"]);
    if (result === "ready") c.card.height = 300;
    if (result === "error") c.fallback.hidden = false;
    if (result === "left") late.leave();
    late.tick();
    late.timeout(); late.leave(); c.tick();
    assert.deepEqual(c.calls, ["meta incomplete timeout", "meta late " + result]);
  });
}
