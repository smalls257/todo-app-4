import { describe, expect, it } from 'vitest';
import { addTodo, clearCompleted, countCompleted, hasCompleted, itemsLeftLabel, removeAll, removeTodo, toggleTodo, type Todo } from './todos';

const sample: Todo[] = [
  { id: 'a', text: 'one', done: false },
  { id: 'b', text: 'two', done: true },
];

describe('addTodo', () => {
  it('appends a trimmed, not-done todo', () => {
    expect(addTodo(sample, '  three ', 'c')).toEqual([...sample, { id: 'c', text: 'three', done: false }]);
  });
  it('ignores blank text', () => {
    expect(addTodo(sample, '   ', 'c')).toEqual(sample);
  });
  it('does not mutate its input', () => {
    addTodo(sample, 'x', 'c');
    expect(sample).toHaveLength(2);
  });
});

describe('toggleTodo', () => {
  it('flips done for the matching id only', () => {
    expect(toggleTodo(sample, 'a')).toEqual([{ id: 'a', text: 'one', done: true }, sample[1]]);
  });
  it('flips back', () => {
    expect(toggleTodo(sample, 'b')[1].done).toBe(false);
  });
});

describe('removeTodo', () => {
  it('drops the matching id', () => {
    expect(removeTodo(sample, 'a')).toEqual([sample[1]]);
  });
  it('leaves the list unchanged for an unknown id', () => {
    expect(removeTodo(sample, 'zzz')).toEqual(sample);
  });
});

describe('itemsLeftLabel', () => {
  it('returns no label for an empty list', () => {
    expect(itemsLeftLabel([])).toBeNull();
  });
  it('uses singular for exactly one todo left', () => {
    const todos: Todo[] = [{ id: 'a', text: 'one', done: false }, { id: 'b', text: 'two', done: true }];
    expect(itemsLeftLabel(todos)).toBe('1 item left');
  });
  it('uses plural for two todos left', () => {
    const todos: Todo[] = [{ id: 'a', text: 'one', done: false }, { id: 'b', text: 'two', done: false }];
    expect(itemsLeftLabel(todos)).toBe('2 items left');
  });
  it('returns "0 items left" when all todos are done', () => {
    const todos: Todo[] = [{ id: 'a', text: 'one', done: true }];
    expect(itemsLeftLabel(todos)).toBe('0 items left');
  });
});

describe('clearCompleted', () => {
  it('removes every done todo and keeps the rest in order', () => {
    const todos: Todo[] = [
      { id: 'a', text: 'one', done: true },
      { id: 'b', text: 'two', done: false },
      { id: 'c', text: 'three', done: true },
    ];
    expect(clearCompleted(todos)).toEqual([todos[1]]);
  });
  it('returns an empty list when all todos are done', () => {
    expect(clearCompleted([{ id: 'a', text: 'one', done: true }])).toEqual([]);
  });
  it('leaves the list unchanged when nothing is done', () => {
    const todos: Todo[] = [{ id: 'a', text: 'one', done: false }];
    expect(clearCompleted(todos)).toEqual(todos);
  });
  it('returns an empty list for empty input', () => {
    expect(clearCompleted([])).toEqual([]);
  });
  it('does not mutate its input', () => {
    clearCompleted(sample);
    expect(sample).toHaveLength(2);
  });
});

describe('hasCompleted', () => {
  it('is true when at least one todo is done', () => {
    expect(hasCompleted(sample)).toBe(true);
  });
  it('is false when no todo is done', () => {
    expect(hasCompleted([sample[0]])).toBe(false);
  });
  it('is false for an empty list', () => {
    expect(hasCompleted([])).toBe(false);
  });
});

describe('removeAll', () => {
  it('returns an empty list for a populated list', () => {
    expect(removeAll(sample)).toEqual([]);
  });
  it('returns an empty list when given an empty list', () => {
    expect(removeAll([])).toEqual([]);
  });
  it('does not mutate its input', () => {
    removeAll(sample);
    expect(sample).toHaveLength(2);
  });
});

describe('countCompleted', () => {
  it('counts only the done todos', () => {
    expect(countCompleted(sample)).toBe(1);
  });
  it('returns 0 for an empty list', () => {
    expect(countCompleted([])).toBe(0);
  });
  it('returns 0 when no todo is done', () => {
    expect(countCompleted([{ id: 'a', text: 'one', done: false }])).toBe(0);
  });
  it('counts every todo when all are done', () => {
    expect(countCompleted(sample.map((t) => ({ ...t, done: true })))).toBe(2);
  });
});
