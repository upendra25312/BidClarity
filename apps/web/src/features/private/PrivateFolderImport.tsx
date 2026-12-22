"use client";

import { useEffect, useRef, useState } from "react";

type LocalFile = { file: File; path: string };
type Entry = {
  name: string;
  isFile: boolean;
  isDirectory: boolean;
  file?: (done: (file: File) => void, failed: (error: Error) => void) => void;
  createReader?: () => {
    readEntries: (
      done: (entries: Entry[]) => void,
      failed: (error: Error) => void,
    ) => void;
  };
};

const allowed = /\.((pdf)|(docx)|(xlsx))$/i;
const maxBatchFiles = 100;
const maxBatchBytes = 128 * 1024 * 1024;

async function walk(entry: Entry, prefix = ""): Promise<LocalFile[]> {
  const path = `${prefix}${entry.name}`;
  if (entry.isFile && entry.file) {
    const file = await new Promise<File>((resolve, reject) =>
      entry.file?.(resolve, reject),
    );
    return [{ file, path }];
  }
  if (!entry.isDirectory || !entry.createReader) return [];
  const reader = entry.createReader();
  const children: Entry[] = [];
  for (;;) {
    const chunk = await new Promise<Entry[]>((resolve, reject) =>
      reader.readEntries(resolve, reject),
    );
    if (chunk.length === 0) break;
    children.push(...chunk);
    if (children.length > maxBatchFiles * 2)
      throw new Error("Folder contains too many items to inspect");
  }
  const result: LocalFile[] = [];
  for (const child of children) result.push(...(await walk(child, `${path}/`)));
  return result;
}

export function PrivateFolderImport({
  upload,
  disabled,
}: {
  upload: (file: File, path: string) => Promise<void>;
  disabled: boolean;
}) {
  const picker = useRef<HTMLInputElement>(null);
  const [items, setItems] = useState<LocalFile[]>([]);
  const [skipped, setSkipped] = useState<string[]>([]);
  const [progress, setProgress] = useState("");
  const [error, setError] = useState("");
  const [running, setRunning] = useState(false);

  useEffect(() => picker.current?.setAttribute("webkitdirectory", ""), []);

  function stage(files: LocalFile[]) {
    const valid = files.filter(({ path }) => allowed.test(path));
    const excluded = files
      .filter(({ path }) => !allowed.test(path))
      .map(({ path }) => path);
    setSkipped(excluded);
    setError("");
    if (
      valid.length > maxBatchFiles ||
      valid.reduce((sum, item) => sum + item.file.size, 0) > maxBatchBytes
    ) {
      setItems([]);
      setError(
        "Select at most 100 supported files and 128 MB per import. Split a larger project into batches.",
      );
      return;
    }
    setItems(valid);
  }

  return (
    <section className="private-folder">
      <h3>Import a project folder</h3>
      <p>
        Choose or drop a local folder. Only PDF, DOCX and XLSX files are copied
        into this laptop’s encrypted project database. Review the list before
        import.
      </p>
      <input
        ref={picker}
        type="file"
        multiple
        aria-label="Choose project folder"
        disabled={disabled || running}
        onChange={(event) => {
          stage(
            Array.from(event.target.files ?? []).map((file) => ({
              file,
              path: file.webkitRelativePath || file.name,
            })),
          );
          event.target.value = "";
        }}
      />
      <fieldset
        className="private-drop"
        onDragOver={(event) => event.preventDefault()}
        onDrop={(event) => {
          event.preventDefault();
          const dropped: Entry[] = [];
          for (const item of Array.from(event.dataTransfer.items)) {
            const entry = item.webkitGetAsEntry?.() as Entry | null;
            if (entry) dropped.push(entry);
          }
          void Promise.all(dropped.map((entry) => walk(entry)))
            .then((groups) => stage(groups.flat()))
            .catch((cause) => setError((cause as Error).message));
        }}
      >
        <legend>Drop project folder</legend>
        Drop a folder here
      </fieldset>
      {items.length > 0 && (
        <>
          <p>
            {items.length} supported files ready. {skipped.length} unsupported
            files skipped.
          </p>
          <ul className="private-file-preview">
            {items.map(({ path }) => (
              <li key={path}>{path}</li>
            ))}
          </ul>
          <button
            type="button"
            disabled={disabled || running}
            onClick={() => {
              void (async () => {
                setRunning(true);
                setError("");
                try {
                  for (let index = 0; index < items.length; index++) {
                    setProgress(
                      `Importing ${index + 1} of ${items.length}: ${items[index].path}`,
                    );
                    await upload(items[index].file, items[index].path);
                  }
                  setProgress(
                    `Imported ${items.length} files. Review partial extractions before drafting questions.`,
                  );
                  setItems([]);
                } catch (cause) {
                  setError(
                    `${(cause as Error).message}. Earlier files remain imported; review the document list.`,
                  );
                } finally {
                  setRunning(false);
                }
              })();
            }}
          >
            Import selected files
          </button>
        </>
      )}
      {skipped.length > 0 && (
        <p>
          Skipped: {skipped.slice(0, 10).join(", ")}
          {skipped.length > 10 ? "…" : ""}
        </p>
      )}
      {progress && <p role="status">{progress}</p>}
      {error && <p role="alert">{error}</p>}
    </section>
  );
}
