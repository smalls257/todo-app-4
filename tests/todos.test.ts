import { describe, expect, it } from 'vitest';
import { addTodo, itemsLeftLabel, removeTodo, toggleTodo, type Todo } from '../src/todos';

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
