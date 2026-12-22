const listeners = new Set();

const state = {
  route: '/home',
  runMode: 'batch',
  connected: false,
  version: '0.1.0',
};

export function getState() { return state; }

export function setState(patch) {
  Object.assign(state, patch);
  listeners.forEach(fn => fn(state));
}

export function subscribe(fn) {
  listeners.add(fn);
  return () => listeners.delete(fn);
}
