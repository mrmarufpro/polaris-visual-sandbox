import { Card, EmptyState, Page } from "@shopify/polaris";

// THE SLOT. The polaris-visual-sandbox skill overwrites this file (at the slot_path
// printed by start-sandbox.sh) with the Polaris JSX it is building, then
// screenshots http://localhost:6090 to compare against a UI reference. Reset to
// this placeholder with `stop-sandbox.sh --reset` (or copy Slot.placeholder.tsx).
export default function Slot() {
  return (
    <Page title="Polaris Visual Sandbox">
      <Card>
        <EmptyState
          heading="Sandbox is ready"
          image="https://cdn.shopify.com/s/files/1/0262/4071/2726/files/emptystate-files.png"
        >
          <p>Overwrite Slot.tsx with the Polaris UI you are building.</p>
        </EmptyState>
      </Card>
    </Page>
  );
}
