export async function privateApi<T>(
  path: string,
  token: string,
  method = "GET",
  body?: BodyInit,
  headers?: Record<string, string>,
): Promise<T> {
  const response = await fetch(`/api/v1/private${path}`, {
    method,
    headers: {
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...headers,
    },
    body,
    cache: "no-store",
  });
  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(
      typeof error.detail === "string"
        ? error.detail
        : `Request failed (${response.status})`,
    );
  }
  if (response.status === 204) return undefined as T;
  return response.json();
}
