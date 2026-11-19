import { createElement, forwardRef, type SVGProps } from 'react';

export interface OpalIconProps extends Omit<SVGProps<SVGSVGElement>, 'ref' | 'fill'> {
  /** Width and height. Default 24. */
  size?: number | string;
  /** Line weight in grid units (the drawing is 24 units wide). Default 1.6. */
  strokeWidth?: number | string;
  /** Show the soft fill layer under the outline. Default true. */
  fill?: boolean;
  /** Accessible name. Without it the icon is hidden from assistive tech. */
  title?: string;
}

/** Builds one icon component from its two path layers. */
export function createIcon(name: string, fillPath: string, strokePath: string) {
  const Icon = forwardRef<SVGSVGElement, OpalIconProps>(function OpalIcon(
    { size = 24, strokeWidth = 1.6, fill = true, title, ...rest },
    ref,
  ) {
    return createElement(
      'svg',
      {
        ref,
        xmlns: 'http://www.w3.org/2000/svg',
        width: size,
        height: size,
        viewBox: '0 0 24 24',
        fill: 'none',
        role: title ? 'img' : undefined,
        'aria-hidden': title ? undefined : true,
        'data-opal-icon': name,
        ...rest,
      },
      title ? createElement('title', null, title) : null,
      fill && fillPath ? createElement('path', { d: fillPath, fill: 'currentColor', fillOpacity: 0.12 }) : null,
      createElement('path', {
        d: strokePath,
        stroke: 'currentColor',
        strokeWidth,
        strokeLinecap: 'round',
        strokeLinejoin: 'round',
      }),
    );
  });
  Icon.displayName = name.replace(/(^|-)(\w)/g, (_, __, c: string) => c.toUpperCase()) + 'Icon';
  return Icon;
}
