import type { Todo } from './todos';

export const STORAGE_KEY = 'todo-app-4:todos';

type KeyValueStore = Pick<Storage, 'getItem' | 'setItem'>;

export function loadTodos(store: KeyValueStore): Todo[] {
  const raw = store.getItem(STORAGE_KEY);
  if (!raw) return [];
  try {
    const parsed: unknown = JSON.parse(raw);
    return Array.isArray(parsed) ? (parsed as Todo[]) : [];
  } catch (error) {
    console.warn('Discarding unreadable saved todos', error);
    return [];
  }
}

export function saveTodos(store: KeyValueStore, todos: readonly Todo[]): void {
  store.setItem(STORAGE_KEY, JSON.stringify(todos));
}
