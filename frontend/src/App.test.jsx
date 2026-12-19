import { render, screen } from "@testing-library/react";
import ChefClaude from "./Cheff";

test("renders Chef Claude heading", () => {
  render(<ChefClaude />);
  const headingElement = screen.getByRole("heading", { name: /chef claude/i });
  expect(headingElement).toBeInTheDocument();
});
