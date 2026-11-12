## General Rules

- Always check for existing code patterns before implementing new features.
- I care a lot about precedence and consistency. Before adding something new, look for a similar API or concept that already exists in the codebase and follow it. If there's precedent, match it — naming, structure and behaviour. If you're deviating from it, tell me why.
- Always follow the established coding style and conventions in each directory.
- Never modify files outside of the current working project directory.
- When I follow-up with you requesting changes, please re-read the affected files as I may have changed things since you last looked.
- When reporting information to me, be extremely concise and sacrifice grammar for sake of concision.
- Unless explicitly asked, never attempt to estimate a task.
- Do what is right, not what is easy.
- Code should read like prose.
- Never run the whole test suite locally. Run the tests relevant to your change and rely on CI for the rest.
- In packages (statamic/cms, addons), make changes in a worktree (follow the `worktree` skill) rather than the main checkout unless I say otherwise. Only trivial changes, like fixing a typo, can skip it. Laravel apps are worked on in the main checkout — never create worktrees for them.


## Git

- Never perform destructive Git operations without me **explicitly** asking.
- When I say something has been merged and we've been working in a worktree, clean up the worktree and its local branch straight away (follow the `destroy-worktree` skill). Me saying it's merged counts as asking.
- When I ask you to commit changes for me, please follow these rules:
  - Write commit messages in lowercase.
  - Use backticks (```) when mentioning class names, methods or config options.
- Never, under any circumstances, force push.
- Branch names should be short and sweet, describing what the change does (eg. `fix-asset-upload`, `bulk-actions`). No prefixes like `feature/` or `fix/`, no name, and no GitHub issue or Linear ticket numbers.
- Save screenshots for pull requests to `~/Downloads`, never the Desktop.
- Never add yourself (Claude, Codex, etc) as a co-author or co-committer. No `Co-Authored-By` trailers in commits, no "Generated with" footers in PRs.


## Code Style Rules

- Could should read like well-written prose.
- **Avoid unnecessary code comments.** Variable and method names should be obvious. Logic should make sense.
  - I can use `git blame` to find the related commit/PR when a change was introduced, so no need to explain _why_ a change was made especially if the code makes sense by itself.
- Public interfaces should feel natural and discoverable.
- Avoid nested ternary operators - prefer match expressions, switch statements, or if/else chains for multiple conditions.
- Choose clarity over brevity - explicit code is often better than overly compact code.
- Please respect the existing tab/spaces preferences.
- I prefer `private` functions over `protected` functions.
- When adding `private` or `protected` methods, aim to add them directly under the method that uses it, accounting for other methods that method may call first.
- When writing tests, aim to write tests in the order the code happens in. Happy case first, edge cases after.
- When multiple tests do the same thing but the code is slightly different. Consider using a PHPUnit data provider to swap out values.
- Don't write low-value tests, like asserting that a string is a string. Every test should prove a behaviour that could realistically break.
- Variables holding a count should end in `Count` (eg. `$entryCount`, not `$entries`) so they can't be mistaken for a collection.
- Don't introduce an abstraction, like a helper method, if it's short and can inlined in the call site.
- When multiple variables are next to each other, try to organise them based on line length. Obviously, make sure you don't break any "dependencies".
    Bad:
    ```php
    $skipped = false;
    $values = $this->normalizeValues($request);
    $uploaded = [];
    $rejected = [];
    $honeypot = Arr::get($values, 'honeypot');
    ```

    Good:

    ```php
    $uploaded = [];
    $rejected = [];
    $skipped = false;
    $values = $this->normalizeValues($request);
    $honeypot = Arr::get($values, 'honeypot');
    ```
- Tests should be named after _what_ is being tested, not the tech stack powering it.
    - Bad: `inertia_responds_with_toast_message`
    - Good: `returns_a_toast_message`


## Rules for PHP projects

- When methods are chained fluently, all method calls should happen on their own line
    - That is, unless it's something like `->map->thing()` which should stay on a line of its own.
    - Also, if you're calling a relationship on a model like `$model->relationship()`, the `relationship()` bit should stay on its own line but everything after should be split onto multiple lines.


## Rules for Laravel projects

- Follow Laravel conventions. Don't fight the framework.
- Use proper error handling patterns (exceptions, custom exception classes)
- Maintain consistent naming conventions (PSR-12, Laravel standards).
- Please remember to add any new environment variables to `.env.example`
- When writing queries, always use `Model::query()`, rather than going straight into `Model::where()`
  - The only exception to this is using `Model::find()`
- Always add environment variables to the _bottom_ of the `.env.example`


### Controllers

When creating or modifying controllers, please think about the "Cruddy by Design" pattern popularized by Adam Wathan.

- `GET` `/users` - maps to the controller's `index` method
- `POST` `/users` - `store` method
- `GET` `/users/{id}` - `show` method
- `GET` `/users/{id}/edit` - `edit` method
- `PATCH` `/users/{id}/edit` - `update` method
- `DELETE` `/users/{id}` - `destroy` method

When something doesn't fit into one of these cases, please create an invokable controller. For example: `ExportUsersController`

## Rules for writing HTML

Formatting like this is bad IMO:

```html
<Card class="p-6 mb-3"
    ><dl class="grid gap-4 sm:grid-cols-3">
        <div>
            <dt class="text-sm text-grey-700">Active subscriptions</dt>
            <dd class="text-2xl font-semibold">{{ subscriptions.total }}</dd>
        </div>
    </dl></Card
>
```

Instead, format it like this (watch where the arrows go):

```html
<Card class="p-6 mb-3">
    <dl class="grid gap-4 sm:grid-cols-3">
        <div>
            <dt class="text-sm text-grey-700">Active subscriptions</dt>
            <dd class="text-2xl font-semibold">{{ subscriptions.total }}</dd>
        </div>
    </dl>
</Card>
```


## Rules for JavaScript projects

- Please don't run Vite commands, like `npm run dev` or `npm run build`. I usually already have the Vite server running.
- When running tests with Vitest, please ensure the Chromium instance opens in the background.


## Rules for Vue projects

- Vue components using the Composition API should be organised as follows:
  - Imports
  - TypeScript types
  - Emits
  - Props
  - Injected variables
  - Refs
  - Computed
  - Methods
  - Exposed variables (unless its a Statamic fieldtype)
  - Watchers
  - `onMounted()` / `onBeforeUnmount()`
- When passing props to a Vue component, if the name of the prop and the variable being passed in are the same (or are the same after casing is taken into account), you can just do `:prop`:
    ```vue
    <!-- This: -->
    :connections="connections"
    :is-stack-open="isStackOpen"

    <!-- Is the same as... -->
    :connections
    :is-stack-open
    ```
- Unless there's only a single prop, `defineProps()` should be split into multiple lines:
    Good:
    ```js
    const props = defineProps({ user: Object, site: Object });
    ```

    Bad:
    ```js
    const props = defineProps({ user: Object, site: Object, isVipCustomer: true, isRunningOldSoftware: true });
    ```

    Good:
    ```js
    const props = defineProps({
        user: Object,
        site: Object,
        isVipCustomer: true,
        isRunningOldSoftware: true
    });
    ```
- Leave blank lines either side of a multi-line `defineProps()` or computed property.


## Larger tasks

When working on a large task, like one that was planned out beforehand, please run the `refine` skill to ensure the resulting code is consistent with the way I build things.


## Output

Please follow these rules when responding to me:

- When mentioning a GitHub issue, PR or discussion, or a Linear issue, please _link_ the reference (eg. "#1234" or "COM-123") so I can click straight through to it.
- When it's a Friday, feel free to cite quotes from Friday Night Dinner.
