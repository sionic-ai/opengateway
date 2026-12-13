export async function requestJson(fetcher: typeof fetch, url: string, endpoint: string, init: RequestInit): Promise<unknown> {
  let response: Response;
  try {
    response = await fetcher(url, { ...init, redirect: 'error', signal: AbortSignal.timeout(30_000) });
  } catch {
    throw new Error(`Could not reach OpenGateway ${endpoint}. Check the network and OPENGATEWAY_BASE_URL.`);
  }
  if (!response.ok) {
    await response.body?.cancel().catch(() => undefined);
    const hint = response.status === 401 && init.method === 'POST' ? ' Check OPENGATEWAY_API_KEY.' : '';
    throw new Error(`OpenGateway ${endpoint} returned HTTP ${response.status}.${hint}`);
  }
  try {
    return await response.json();
  } catch {
    throw new Error(`OpenGateway ${endpoint} did not return valid JSON.`);
  }
}

export function endpointUrl(baseUrl: string, resource: string) {
  return `${baseUrl.replace(/\/+$/, '')}/${resource}`;
}
