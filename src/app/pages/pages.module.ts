import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Routes } from '@angular/router';
import { HomeComponent } from './home/home.component';
import { ViewComponent } from './layout/view/view.component';
import { SharedModule } from '../shared/shared.module';
import { LayoutComponent } from './layout/layout.component';
import { MenuComponent } from './layout/view/menu/menu.component';
import { GenAiInputComponent } from './layout/view/gen-ai-input/gen-ai-input.component';
import { GenAiOutputComponent } from './layout/view/gen-ai-output/gen-ai-output.component';
import { LlmComparisonComponent } from './llm-comparison/llm-comparison.component';
// import { DrawerComponent } from '../shared/components/drawer/drawer.component';
import { MatSidenavModule } from '@angular/material/sidenav';

export const routes: Routes = [
  { path: '', component: HomeComponent, pathMatch: 'full' },
  // { path: '', component: DrawerComponent, pathMatch: 'full' },
  // { path: 'llm-comparison', component: LlmComparisonComponent, pathMatch: 'full' },
  {
    path: 'view/:nav',
    component: LayoutComponent,
    // children: [
    //   {
    //     path: ':tab',
    //     component: ViewComponent,
    //   },
    // ],
  },
];

@NgModule({
  declarations: [
    HomeComponent,
    ViewComponent,
    LayoutComponent,
    MenuComponent,
    GenAiInputComponent,
    GenAiOutputComponent,
    LlmComparisonComponent,
  ],
  imports: [CommonModule, RouterModule.forChild(routes), SharedModule],
})
export class PagesModule {}
