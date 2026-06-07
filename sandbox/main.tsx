import "@shopify/polaris/build/esm/styles.css";
import { createRoot } from "react-dom/client";
import SandboxProvider from "./SandboxProvider";
import Slot from "./Slot";

// Recursive no-op stub so accidentally-imported app components that reach for the
// App Bridge global — including nested calls like shopify.modal.show() — degrade
// to no-ops instead of hard-crashing the isolated preview.
const noopFn = () => undefined;
const deepStub: unknown = new Proxy(noopFn, {
  get: () => deepStub,
  apply: () => undefined,
});
(window as unknown as { shopify: unknown }).shopify = deepStub;

const container = document.getElementById("root");
if (!container) throw new Error("Sandbox root element #root not found");

createRoot(container).render(
  <SandboxProvider>
    <Slot />
  </SandboxProvider>
);
