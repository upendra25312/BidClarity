"use client";

import { useCallback, useEffect, useState } from "react";
import type { components } from "@/lib/api/generated/schema";
import { PrivateFolderImport } from "./PrivateFolderImport";
import { PrivateClarifications } from "./PrivateClarifications";
import { privateApi as api } from "./privateApi";

type Project = components["schemas"]["PrivateProject"];
type Document = components["schemas"]["PrivateDocumentInfo"];
type DocumentDetail = components["schemas"]["PrivateDocumentDetail"];

const sessionKey = "bidclarity-private-session";

export function PrivateWorkspace() {
  const [token, setToken] = useState("");
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [projects, setProjects] = useState<Project[]>([]);
  const [projectName, setProjectName] = useState("");
  const [selected, setSelected] = useState<Project | null>(null);
  const [documents, setDocuments] = useState<Document[]>([]);
  const [opened, setOpened] = useState<DocumentDetail | null>(null);
  const [memberName, setMemberName] = useState("");
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [busy, setBusy] = useState(false);

  const refreshProjects = useCallback(async (currentToken: string) => {
    setProjects(await api<Project[]>("/projects", currentToken));
  }, []);
  const refreshDocuments = useCallback(
    async (projectId: string, currentToken: string) => {
      setDocuments(
        await api<Document[]>(`/projects/${projectId}/documents`, currentToken),
      );
    },
    [],
  );
  useEffect(() => {
    const saved = sessionStorage.getItem(sessionKey);
    if (saved) {
      refreshProjects(saved)
        .then(() => setToken(saved))
        .catch(() => sessionStorage.removeItem(sessionKey));
    }
  }, [refreshProjects]);

  async function action(task: () => Promise<void>) {
    setBusy(true);
    setError("");
    setNotice("");
    try {
      await task();
    } catch (cause) {
      setError((cause as Error).message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="page private-page">
      <div className="eyebrow">LOCAL PRIVATE WORKSPACE · NO MODEL CALLS</div>
      <h1>Review a customer project on your laptop.</h1>
      <p className="lead">
        Import a customer project folder, inspect the extracted documents, draft
        source-linked clarification questions, and issue an approved client
        workbook. Documents stay in the local private database on the host
        laptop.
      </p>
      <p className="alert">
        Use only with client processing approval, a trusted HTTPS hostname and
        your team’s configured accounts. Never put private documents in the
        public GitHub Pages preview.
      </p>
      {error && (
        <p role="alert" className="alert">
          {error}
        </p>
      )}
      {notice && (
        <p role="status" className="note">
          {notice}
        </p>
      )}
      {!token ? (
        <section className="card private-card">
          <h2>Team sign in</h2>
          <form
            onSubmit={(event) => {
              event.preventDefault();
              void action(async () => {
                const result = await api<{ token: string }>(
                  "/login",
                  "",
                  "POST",
                  JSON.stringify({ username, password }),
                  { "Content-Type": "application/json" },
                );
                sessionStorage.setItem(sessionKey, result.token);
                setPassword("");
                setToken(result.token);
                await refreshProjects(result.token);
              });
            }}
          >
            <label htmlFor="private-user">Username</label>
            <input
              id="private-user"
              autoComplete="username"
              value={username}
              onChange={(event) => setUsername(event.target.value)}
              required
            />
            <label htmlFor="private-password">Password</label>
            <input
              id="private-password"
              type="password"
              autoComplete="current-password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              required
            />
            <button disabled={busy} type="submit">
              Sign in
            </button>
          </form>
        </section>
      ) : (
        <>
          <div className="private-toolbar">
            <strong>Private session</strong>
            <button
              type="button"
              className="secondary"
              onClick={() => {
                void action(async () => {
                  await api<void>("/logout", token, "POST");
                  sessionStorage.removeItem(sessionKey);
                  setToken("");
                  setSelected(null);
                  setOpened(null);
                  setProjects([]);
                });
              }}
            >
              Sign out
            </button>
          </div>
          <div className="private-grid">
            <section className="card private-card">
              <h2>Projects</h2>
              <form
                onSubmit={(event) => {
                  event.preventDefault();
                  void action(async () => {
                    const project = await api<Project>(
                      "/projects",
                      token,
                      "POST",
                      JSON.stringify({ name: projectName }),
                      { "Content-Type": "application/json" },
                    );
                    setProjectName("");
                    await refreshProjects(token);
                    setSelected(project);
                    setDocuments([]);
                    setOpened(null);
                  });
                }}
              >
                <label htmlFor="project-name">New project alias</label>
                <input
                  id="project-name"
                  value={projectName}
                  onChange={(event) => setProjectName(event.target.value)}
                  maxLength={120}
                  required
                />
                <button disabled={busy} type="submit">
                  Create project
                </button>
              </form>
              <div className="private-list">
                {projects.map((project) => (
                  <button
                    type="button"
                    key={project.id}
                    className="secondary"
                    onClick={() => {
                      void action(async () => {
                        setSelected(project);
                        setOpened(null);
                        await refreshDocuments(project.id, token);
                      });
                    }}
                  >
                    {project.name} · {project.role}
                  </button>
                ))}
              </div>
            </section>
            <section className="card private-card">
              <h2>{selected ? selected.name : "Select a project"}</h2>
              {selected && (
                <>
                  <p>
                    Access: {selected.role}. Documents remain on the host
                    laptop; each original and extraction is encrypted before
                    storage.
                  </p>
                  <label htmlFor="private-file">
                    PDF, DOCX or XLSX · maximum 8 MB
                  </label>
                  <input
                    id="private-file"
                    type="file"
                    accept=".pdf,.docx,.xlsx"
                    disabled={busy}
                    onChange={(event) => {
                      const file = event.target.files?.[0];
                      if (!file || !selected) return;
                      void action(async () => {
                        await api(
                          `/projects/${selected.id}/documents`,
                          token,
                          "POST",
                          file,
                          {
                            "Content-Type": "application/octet-stream",
                            "X-Document-Name": file.name,
                          },
                        );
                        await refreshDocuments(selected.id, token);
                        setNotice(
                          "Document stored. Check extraction status and unprocessed content before using it.",
                        );
                      });
                      event.target.value = "";
                    }}
                  />
                  <PrivateFolderImport
                    disabled={busy}
                    upload={async (file, path) => {
                      await api(
                        `/projects/${selected.id}/documents`,
                        token,
                        "POST",
                        file,
                        {
                          "Content-Type": "application/octet-stream",
                          "X-Document-Name": path,
                        },
                      );
                      await refreshDocuments(selected.id, token);
                    }}
                  />
                  {selected.role === "owner" && (
                    <form
                      onSubmit={(event) => {
                        event.preventDefault();
                        void action(async () => {
                          await api<void>(
                            `/projects/${selected.id}/members`,
                            token,
                            "POST",
                            JSON.stringify({ username: memberName }),
                            { "Content-Type": "application/json" },
                          );
                          setMemberName("");
                          setNotice("Team member added to this project.");
                        });
                      }}
                    >
                      <label htmlFor="member-name">
                        Add an existing team account
                      </label>
                      <div className="private-inline">
                        <input
                          id="member-name"
                          value={memberName}
                          onChange={(event) =>
                            setMemberName(event.target.value)
                          }
                          required
                        />
                        <button disabled={busy} type="submit">
                          Add member
                        </button>
                      </div>
                    </form>
                  )}
                  <h3>Documents</h3>
                  <div className="private-list">
                    {documents.map((document) => (
                      <div key={document.id} className="private-document">
                        <button
                          type="button"
                          className="secondary"
                          onClick={() => {
                            void action(async () =>
                              setOpened(
                                await api<DocumentDetail>(
                                  `/projects/${selected.id}/documents/${document.id}`,
                                  token,
                                ),
                              ),
                            );
                          }}
                        >
                          {document.name} · {document.extraction_status}
                        </button>
                        {selected.role === "owner" && (
                          <button
                            type="button"
                            className="quiet"
                            onClick={() => {
                              if (
                                !confirm(
                                  `Delete ${document.name}, its linked questions and all stored client workbook issues for this project?`,
                                )
                              )
                                return;
                              void action(async () => {
                                await api<void>(
                                  `/projects/${selected.id}/documents/${document.id}`,
                                  token,
                                  "DELETE",
                                );
                                setOpened(null);
                                await refreshDocuments(selected.id, token);
                                setNotice(
                                  "Document, linked questions and stored workbook issues deleted from the application database.",
                                );
                              });
                            }}
                          >
                            Delete
                          </button>
                        )}
                      </div>
                    ))}
                  </div>
                  {opened && (
                    <article className="private-extract">
                      <h3>{opened.name}</h3>
                      <p>
                        SHA-256: <code>{opened.sha256}</code>
                      </p>
                      <p>
                        Extraction: {opened.extraction_status}.{" "}
                        {opened.unprocessed.join("; ")}
                      </p>
                      <pre>
                        {opened.text ||
                          "No extractable text; manual review required."}
                      </pre>
                      <button
                        type="button"
                        className="secondary"
                        onClick={() => {
                          void action(async () => {
                            const response = await fetch(
                              `/api/v1/private/projects/${selected.id}/documents/${opened.id}/original`,
                              { headers: { Authorization: `Bearer ${token}` } },
                            );
                            if (!response.ok)
                              throw new Error("Original unavailable");
                            const url = URL.createObjectURL(
                              await response.blob(),
                            );
                            const link = document.createElement("a");
                            link.href = url;
                            link.download = opened.name;
                            link.click();
                            setTimeout(() => URL.revokeObjectURL(url), 1000);
                          });
                        }}
                      >
                        Download original
                      </button>
                    </article>
                  )}
                  <PrivateClarifications
                    key={selected.id}
                    project={selected}
                    opened={opened}
                    token={token}
                    sourceVersion={documents
                      .map((item) => `${item.id}:${item.sha256}`)
                      .join("|")}
                  />
                  {selected.role === "owner" && (
                    <button
                      type="button"
                      className="quiet"
                      onClick={() => {
                        if (
                          !confirm(
                            `Delete project ${selected.name} and all documents?`,
                          )
                        )
                          return;
                        void action(async () => {
                          await api<void>(
                            `/projects/${selected.id}`,
                            token,
                            "DELETE",
                          );
                          setSelected(null);
                          setOpened(null);
                          setDocuments([]);
                          await refreshProjects(token);
                          setNotice(
                            "Project and its documents deleted from the application database.",
                          );
                        });
                      }}
                    >
                      Delete project and documents
                    </button>
                  )}
                </>
              )}
            </section>
          </div>
        </>
      )}
    </div>
  );
}
