# auth security

Passwords use scrypt with independent 128-bit salts, N=32768, r=8 and p=1. Inputs are bounded and login failures are generic. A process-local request budget limits authentication attempts by peer address. Cookies use SameSite Strict and Secure in production. Mutations reject cross-site origin and fetch metadata. Deployment needs HTTPS and a shared rate limiter if scaled across processes.
