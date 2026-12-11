import { Navigation } from "../components/navigation";

export default function Home() {
  return (
    <>
      <Navigation />
      <main className="shell py-12">
        <h1 className="text-4xl font-bold">Industrial sealing intelligence</h1>
        <p className="mt-4">An independent engineering project for seal inspection and hydraulic condition monitoring.</p>
      </main>
    </>
  );
}
