import type { components } from './api'
export type Data = components['schemas']
export async function call<T>(route: string, body?: Data['Request']):Promise<T>{
  const response = await fetch('/api/v1/' + route, body ? {
    method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(body)
  } : {})
  if(!response.ok) throw new Error(String(response.status))
  return await response.json() as T
}
