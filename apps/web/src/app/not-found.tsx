import Link from "next/link";
export default function NotFound() {
  return (
    <div className="page">
      <h1>Workspace not found</h1>
      <Link href="/opportunities">Return to opportunities</Link>
    </div>
  );
}
