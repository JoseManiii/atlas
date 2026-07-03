/** @type {import("next").NextConfig} */
const nextConfig = {
  output: "standalone",
  transpilePackages: ["@atlas/shared", "@atlas/ui"],
};

export default nextConfig;
