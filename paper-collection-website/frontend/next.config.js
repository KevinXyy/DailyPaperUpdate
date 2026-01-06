/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  images: {
    domains: ['arxiv.org'],
  },
  output: 'standalone',
}

module.exports = nextConfig
