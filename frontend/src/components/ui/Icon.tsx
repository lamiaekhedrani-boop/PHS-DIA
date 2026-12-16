const paths = {
  menu: 'M4 6h16M4 12h16M4 18h16', close: 'm6 6 12 12M18 6 6 18',
  dashboard: 'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
  users: 'M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2M16 7a4 4 0 1 1-8 0 4 4 0 0 1 8 0Z',
  pulse: 'M2 12h5l3-7 4 14 3-7h5', alert: 'M12 3 2 21h20L12 3Zm0 6v5m0 3v1',
  file: 'M5 3h10l4 4v14H5zM9 11h6m-6 4h6', calendar: 'M4 6h16v15H4zM8 3v6m8-6v6M4 11h16',
  search: 'm16 16 5 5M18 10a8 8 0 1 1-16 0 8 8 0 0 1 16 0Z', chevron: 'm6 9 6 6 6-6',
  check: 'm4 12 5 5L20 6', arrow: 'M4 12h16m-6-6 6 6-6 6', shield: 'm12 2 8 4v6c0 5-8 10-8 10S4 17 4 12V6z',
  upload: 'M4 16v5h16v-5M12 16V3M7 8l5-5 5 5', settings: 'M4 6h16M4 12h16M4 18h16M8 4v4m8 2v4m-5 2v4',
}
export type IconName = keyof typeof paths
export function Icon({ name, size = 20 }: { name: IconName; size?: number }) {
  return <svg aria-hidden="true" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round"><path d={paths[name]} /></svg>
}
