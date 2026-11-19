export interface OpalIconData {
  name: string;
  label: string;
  status: 'set' | 'draft' | 'mockup';
  /** Path for the soft fill layer; empty for line-only icons. */
  fill: string;
  /** Path for the outline layer. */
  stroke: string;
}
