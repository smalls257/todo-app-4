export interface Todo {
  id: string;
  text: string;
  done: boolean;
}

export function addTodo(todos: readonly Todo[], text: string, id: string): Todo[] {
  const trimmed = text.trim();
  if (!trimmed) return [...todos];
  return [...todos, { id, text: trimmed, done: false }];
}

export function toggleTodo(todos: readonly Todo[], id: string): Todo[] {
  return todos.map((todo) => (todo.id === id ? { ...todo, done: !todo.done } : todo));
}

export function removeTodo(todos: readonly Todo[], id: string): Todo[] {
  return todos.filter((todo) => todo.id !== id);
}

export function itemsLeftLabel(todos: readonly Todo[]): string | null {
  if (todos.length === 0) return null;
  const left = todos.filter((todo) => !todo.done).length;
  return `${left} ${left === 1 ? 'item' : 'items'} left`;
}

export function clearCompleted(todos: readonly Todo[]): Todo[] {
  return todos.filter((todo) => !todo.done);
}

export function removeAll(_todos: readonly Todo[]): Todo[] {
  return [];
}

export function countCompleted(todos: readonly Todo[]): number {
  return todos.filter((todo) => todo.done).length;
}

export function hasCompleted(todos: readonly Todo[]): boolean {
  return todos.some((todo) => todo.done);
}
