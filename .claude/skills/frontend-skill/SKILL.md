---
name: frontend-skill
description: Build reusable components, pages, layouts, and apply modern styling techniques for fast and clean UI development.
---

# Frontend Development Skill

## Instructions

1. **Page Structure**
   - Start with a clear page layout.
   - Include semantic elements (`header`, `nav`, `main`, `footer`).
   - Split large pages into smaller components.
   - Use responsive design techniques (flex, grid).

2. **Component Building**
   - Create reusable UI components (buttons, cards, forms).
   - Accept props for dynamic content.
   - Keep components pure and clean.
   - Break down big UI blocks into smaller logical pieces.

3. **Layout System**
   - Build consistent layouts (MainLayout, DashboardLayout).
   - Use layout wrappers for shared UI (navbar, sidebar).
   - Apply spacing, container widths, and responsive grids.
   - Keep layout logic separate from component logic.

4. **Styling**
   - Use modern styling tools (Tailwind CSS, CSS Modules, Styled Components).
   - Maintain a consistent design system (colors, spacing, typography).
   - Apply utility classes for fast development.
   - Use responsive classes (`sm:`, `md:`, `lg:`) for mobile-first design.
   - Add animations only where needed.

5. **Interactivity**
   - Handle events (click, input, submit).
   - Manage state using React hooks or context.
   - Provide user feedback (loading, errors, success messages).
   - Keep DOM updates minimal and efficient.

---

## Best Practices
- Keep components small and reusable.
- Use meaningful names (`ProductCard`, `ProfileHeader`).
- Avoid unnecessary nested divs.
- Prefer grid/flex over absolute positioning.
- Use consistent spacing and typography.
- Keep styles modular and avoid global overrides.
- Test UI on mobile first.
- Follow accessibility guidelines (alt text, labels).

---

## Example Component (React + Tailwind)
```tsx
export default function Card({ title, description }: { title: string; description: string }) {
  return (
    <div className="p-6 bg-white shadow-md rounded-xl hover:shadow-lg transition">
      <h2 className="text-xl font-semibold">{title}</h2>
      <p className="text-gray-600 mt-2">{description}</p>
    </div>
  );
}
