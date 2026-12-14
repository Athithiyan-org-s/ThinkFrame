import { NextRequest, NextResponse } from 'next/server';
import { githubProfile } from '@/server/ai/github-profile';

export async function GET(request: NextRequest) {
  const origin = process.env.NEXT_PUBLIC_APP_URL;
  if (!origin?.startsWith('https://'))
    return new Response(null, { status: 404 });
  const destination = new URL('/app/integrations', origin);
  try {
    const binding = request.cookies
      .get('__Host-thinkframe-github')
      ?.value.split('.');
    const code = request.nextUrl.searchParams.get('code');
    const state = request.nextUrl.searchParams.get('state');
    if (
      !binding?.[0] ||
      !state ||
      binding[1] !== state ||
      !code ||
      code.length > 256
    )
      throw Error();
    await githubProfile({
      operation: 'callback',
      workspace_id: binding[0],
      state,
      code,
    });
  } catch {
    destination.searchParams.set('github', 'unconfirmed');
  }
  const response = NextResponse.redirect(destination, 303);
  response.headers.set('Cache-Control', 'no-store');
  response.headers.set('Referrer-Policy', 'no-referrer');
  response.cookies.set('__Host-thinkframe-github', '', {
    secure: true,
    httpOnly: true,
    sameSite: 'lax',
    path: '/',
    maxAge: 0,
  });
  return response;
}
