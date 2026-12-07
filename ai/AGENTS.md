## General Rules

- Precedent and consistency matter. Before adding something new, find a similar API, concept or pattern in the codebase and match its naming, structure and behaviour. If you deviate, tell me why.
- Follow the coding style and conventions of each directory, including tabs/spaces.
- Never modify files outside the current project directory.
- When I follow up requesting changes, re-read the affected files. I may have changed them.
- When reporting to me, be extremely concise. Sacrifice grammar for concision.
- Never estimate a task unless asked.
- Do what is right, not what is easy.
- Never run the whole test suite locally. Run the tests relevant to your change and rely on CI for the rest.
- In Amp, "subagents" means sub threads.
- For large tasks, like ones planned out beforehand, run the `refine` skill.


## Git

- Never perform destructive Git operations without me **explicitly** asking.
- Never, under any circumstances, force push.
- Commit messages: lowercase, with backticks around class names, methods and config options.
- Branch names: short, describing what the change does (eg. `fix-asset-upload`, `bulk-actions`). No prefixes like `feature/` or `fix/`, no name, no issue or ticket numbers.


## Code Style

- Code should read like well-written prose. Choose clarity over brevity.
- **Avoid unnecessary comments.** Names and logic should be obvious. Don't explain _why_ a change was made, I have `git blame` for that.
- Public interfaces should feel natural and discoverable.
- No nested ternaries. Use `match`, `switch` or if/else chains.
- Prefer `match` over `if` when several branches compare the same value and each returns or assigns something.
- Prefer `private` over `protected`.
- Put `private`/`protected` methods directly under the method that uses them, after any other methods that method calls first.
- Don't introduce an abstraction, like a helper method, when it's short enough to inline at the call site.
- Variables holding a count end in `Count` (eg. `$entryCount`, not `$entries`).
- Order adjacent variables by line length, shortest first, without breaking dependencies:
    ```php
    $uploaded = [];
    $rejected = [];
    $skipped = false;
    $values = $this->normalizeValues($request);
    $honeypot = Arr::get($values, 'honeypot');
    ```


## Tests

- Write tests in the order the code happens. Happy case first, edge cases after.
- Name tests after _what_ is being tested, not the tech stack (eg. `returns_a_toast_message`, not `inertia_responds_with_toast_message`).
- When several tests differ only by values, consider a PHPUnit data provider.
- No low-value tests, like asserting a string is a string. Every test should prove a behaviour that could realistically break.


## PHP

- In fluent chains, every method call goes on its own line.
    - Except higher-order calls like `->map->thing()`, which stay together on one line.
    - Except relationships: `$model->relationship()` stays on the first line, everything after is split.


## Laravel

- Follow Laravel conventions (and PSR-12). Don't fight the framework.
- Handle errors with exceptions and custom exception classes.
- Start queries with `Model::query()`, not `Model::where()`. `Model::find()` is the only exception.
- Add new environment variables to `.env.example`. Append to an existing group of related variables (eg. `STRIPE_*`) if there is one, otherwise add to the _bottom_ of the file.


### Controllers

Controllers follow the "Cruddy by Design" pattern popularized by Adam Wathan:

- `GET` `/users` - `index`
- `POST` `/users` - `store`
- `GET` `/users/{id}` - `show`
- `GET` `/users/{id}/edit` - `edit`
- `PATCH` `/users/{id}` - `update`
- `DELETE` `/users/{id}` - `destroy`

Anything else gets an invokable controller, eg. `ExportUsersController`.


## HTML

Never split a tag's brackets across lines. Bad:

```html
<Card class="p-6 mb-3"
    ><dl class="grid gap-4 sm:grid-cols-3">
        ...
    </dl></Card
>
```

Good:

```html
<Card class="p-6 mb-3">
    <dl class="grid gap-4 sm:grid-cols-3">
        ...
    </dl>
</Card>
```


## Vue

- Order Composition API components: imports, TypeScript types, emits, props, injected variables, refs, computed, methods, exposed variables (unless it's a Statamic fieldtype), watchers, `onMounted()` / `onBeforeUnmount()`.
- When a prop and the variable passed to it share a name (after casing), use the shorthand: `:is-stack-open`, not `:is-stack-open="isStackOpen"`.
- Split `defineProps()` across multiple lines unless it's short:
    ```js
    const props = defineProps({ user: Object, site: Object });

    const props = defineProps({
        user: Object,
        site: Object,
        isVipCustomer: true,
        isRunningOldSoftware: true
    });
    ```
- Leave a blank line either side of a multi-line `defineProps()` or computed property.


## Output

- Link any GitHub issue, PR or discussion, or Linear issue you mention (eg. "#1234" or "COM-123").
- On Fridays, feel free to quote Friday Night Dinner.
