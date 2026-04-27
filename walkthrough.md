# Mini VCS Walkthrough

We have successfully rebuilt the core concepts of Git in Python from scratch using a strict Merkle-Tree and persistent data structure paradigm. No external libraries were used for the domain logic.

## Architecture Highlights
- **Strict Separation of Concerns**: We architected the system using three hard layers. 
  - `cli/` and `main.py` parse arguments and catch UI errors. They have zero knowledge of hashes.
  - `repo/repository.py` is the orchestrator facade. It hydrates Trees, maintains Index stages, writes HEAD files, and executes complex state transitions like Checkout and Commits.
  - `core/` contains pure, mathematical data structures (`Tree`, `Blob`, `Commit`, `Hashing`, `Persistent Tree`).
- **Deduplication via Structural Sharing**: The core persistent data structure (`core/persistent_tree.py`) leverages recursive node reassignment. When a file deep inside `src/utils.py` changes, the exact same `tests/` Tree object reference in memory is safely shared into the new commit. Data relies exclusively on hash signatures to intercept duplicate entries at the `ObjectStore` disk boundaries.
- **Trie Indexing**: Staged filesystem paths are stored using a Trie map to enable immediate and highly efficient nested-path aggregation.

## Implemented Commands Workflow

> [!NOTE]
> Run the custom `run_test.py` provided to see the CLI in action. A sample sequence of operations matching your required flow is supported.

### Getting Started

```powershell
python main.py init
```
*Creates the bare `.repo/` infrastructure (index, refs, and objects folders).*

```powershell
python main.py add file.txt src/main.py
```
*Stores individual binary blobs sequentially using content-addressable hashing, and binds them to the Trie Index.*

```powershell
python main.py commit -m "Initial architecture" --debug
```
*The core `update_tree_path()` compiles the staging Trie on top of HEAD. With the `--debug` flag natively included, it highlights exclusively those exact folders dynamically cloned (New Nodes), alongside the untouched siblings naturally mapped dynamically in memory (Reused Nodes).*

### History & Reversion

```powershell
python main.py log
```
*Navigates through the immutable linked list connecting each snapshot (`Commit`) backward to its parent.*

```powershell
python main.py diff file.txt
```
*Emits an intra-blob string comparison from what resides in `HEAD` Tree directly against the physical OS File counterpart.*

```powershell
python main.py checkout <commit-hash>
```
*Evicts indexed data and overwrites OS structural nodes mimicking exactly what the Tree hierarchy defined natively stored disk payloads via `ObjectStore` lazy initialization.*
