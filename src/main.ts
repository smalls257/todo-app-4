import './style.css';
import { loadTodos, saveTodos } from './storage';
import { addTodo, clearCompleted, hasCompleted, itemsLeftLabel, markAllComplete, removeTodo, toggleTodo, type Todo } from './todos';

const form = document.querySelector<HTMLFormElement>('#todo-form')!;
const input = document.querySelector<HTMLInputElement>('#todo-input')!;
const list = document.querySelector<HTMLUListElement>('#todo-list')!;
const count = document.querySelector<HTMLParagraphElement>('#todo-count')!;
const clearButton = document.querySelector<HTMLButtonElement>('#clear-completed')!;
const markAllButton = document.querySelector<HTMLButtonElement>('#mark-all-complete')!;

let todos: Todo[] = loadTodos(localStorage);

function update(next: Todo[]): void {
  todos = next;
  saveTodos(localStorage, todos);
  render();
}

function render(): void {
  list.replaceChildren(...todos.map(renderTodo));
  const label = itemsLeftLabel(todos);
  count.hidden = label === null;
  count.textContent = label ?? '';
  clearButton.hidden = !hasCompleted(todos);
  markAllButton.hidden = todos.every((todo) => todo.done);
}

function renderTodo(todo: Todo): HTMLLIElement {
  const item = document.createElement('li');
  item.className = todo.done ? 'todo done' : 'todo';
  item.dataset.id = todo.id;

  const label = document.createElement('label');
  const checkbox = document.createElement('input');
  checkbox.type = 'checkbox';
  checkbox.checked = todo.done;
  checkbox.addEventListener('change', () => update(toggleTodo(todos, todo.id)));
  const text = document.createElement('span');
  text.className = 'todo-text';
  text.textContent = todo.text;
  label.append(checkbox, text);

  const remove = document.createElement('button');
  remove.type = 'button';
  remove.className = 'delete';
  remove.textContent = 'Delete';
  remove.setAttribute('aria-label', `Delete ${todo.text}`);
  remove.addEventListener('click', () => update(removeTodo(todos, todo.id)));

  item.append(label, remove);
  return item;
}

form.addEventListener('submit', (event) => {
  event.preventDefault();
  update(addTodo(todos, input.value, crypto.randomUUID()));
  input.value = '';
  input.focus();
});

clearButton.addEventListener('click', () => update(clearCompleted(todos)));
markAllButton.addEventListener('click', () => update(markAllComplete(todos)));

render();
