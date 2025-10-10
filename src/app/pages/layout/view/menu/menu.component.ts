import { Component, Input, OnInit, SimpleChanges } from '@angular/core';
import { ActivatedRoute, Router } from '@angular/router';
import { SessionService } from 'src/app/shared/providers/session.service';
import { Tab } from 'src/app/shared/types/tenant.types';

@Component({
  selector: 'app-menu',
  templateUrl: './menu.component.html',
  styleUrls: ['./menu.component.scss'],
  standalone: false,
})
export class MenuComponent implements OnInit {
  @Input() menuItems!: Tab[];
  @Input() selectedIndex: number = 0;

  constructor(
    private router: Router,
    private route: ActivatedRoute,
    private sessionService: SessionService
  ) {}

  ngOnInit(): void {
    // console.log(this.menuItems);
  }

  ngOnChanges(changes: SimpleChanges) {
    //re-generate session id for chat component
    this.sessionService.generateSessionId();
  }
  onTabChange(event: any) {
    const route = this.menuItems[event.index].route;
    this.router.navigate([], {
      queryParams: { tab: route },
      relativeTo: this.route,
    });
  }
}
