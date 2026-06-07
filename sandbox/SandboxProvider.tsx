import { AppProvider as PolarisAppProvider, Frame } from "@shopify/polaris";
import translations from "@shopify/polaris/locales/en.json";
import type { ReactNode } from "react";

export default function SandboxProvider({ children }: { children: ReactNode }) {
  return (
    <PolarisAppProvider i18n={translations}>
      <Frame>{children}</Frame>
    </PolarisAppProvider>
  );
}
