<svg class="ui-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">
@switch($name)
@case('search')<circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 4 4"/>@break
@case('reset')<path d="M3 10a9 9 0 1 1 2 8M3 4v6h6"/>@break
@case('refresh')<path d="M3 10a9 9 0 0 1 15-6l3 3M21 3v4h-4M21 14a9 9 0 0 1-15 6l-3-3M3 21v-4h4"/>@break
@case('clock')<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>@break
@case('calendar')<rect x="3" y="5" width="18" height="16" rx="3"/><path d="M7 3v4M17 3v4M3 11h18M8 15h2M14 15h2"/>@break
@case('check')<path d="m5 12 4 4L19 6"/>@break
@case('grid')<rect x="3" y="3" width="7" height="7" rx="2"/><rect x="14" y="3" width="7" height="7" rx="2"/><rect x="3" y="14" width="7" height="7" rx="2"/><rect x="14" y="14" width="7" height="7" rx="2"/>@break
@case('arrow')<path d="M5 12h14m-6-6 6 6-6 6"/>@break
@case('back')<path d="M19 12H5m6-6-6 6 6 6"/>@break
@case('plus')<path d="M12 5v14M5 12h14"/>@break
@case('code')<path d="m7 7-5 5 5 5m10-10 5 5-5 5M14 4l-4 16"/>@break
@case('board')<rect x="4" y="4" width="16" height="17" rx="3"/><rect x="8" y="2" width="8" height="5" rx="2"/><path d="M8 11h8M8 15h5"/>@break
@endswitch
</svg>
