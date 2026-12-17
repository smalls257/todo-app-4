import { describe, expect, it } from 'vitest';
import { STORAGE_KEY, loadTodos, saveTodos } from '../src/storage';

function fakeStore(initial: Record<string, string> = {}) {
  const data = { ...initial };
  return { getItem: (k: string) => data[k] ?? null, setItem: (k: string, v: string) => void (data[k] = v) };
}

describe('storage', () => {
  it('round-trips todos', () => {
    const store = fakeStore();
    const todos = [{ id: 'a', text: 'one', done: true }];
    saveTodos(store, todos);
    expect(loadTodos(store)).toEqual(todos);
  });
  it('returns empty when nothing is saved', () => {
    expect(loadTodos(fakeStore())).toEqual([]);
  });
  it('returns empty for corrupt data', () => {
    expect(loadTodos(fakeStore({ [STORAGE_KEY]: '{nope' }))).toEqual([]);
  });
});
