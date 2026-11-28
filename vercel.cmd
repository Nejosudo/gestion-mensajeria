@echo off
setlocal
set "PATH=C:\Users\ASUS\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin;C:\Users\ASUS\.cache\codex-runtimes\codex-primary-runtime\dependencies\bin\fallback;%PATH%"
pnpm dlx vercel %*
