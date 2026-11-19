<script>
  /** @type {import('./types').OpalIconData} */
  export let icon;
  /** Width and height. */
  export let size = 24;
  /** Line weight in grid units (the drawing is 24 units wide). */
  export let strokeWidth = 1.6;
  /** Show the soft fill layer under the outline. */
  export let fill = true;
  /** Accessible name. Without it the icon is hidden from assistive tech. */
  export let title = undefined;
</script>

<svg
  xmlns="http://www.w3.org/2000/svg"
  width={size}
  height={size}
  viewBox="0 0 24 24"
  fill="none"
  role={title ? 'img' : undefined}
  aria-hidden={title ? undefined : 'true'}
  data-opal-icon={icon.name}
  {...$$restProps}
>
  {#if title}<title>{title}</title>{/if}
  {#if fill && icon.fill}<path d={icon.fill} fill="currentColor" fill-opacity="0.12" />{/if}
  <path d={icon.stroke} stroke="currentColor" stroke-width={strokeWidth} stroke-linecap="round" stroke-linejoin="round" />
</svg>
