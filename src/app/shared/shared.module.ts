import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule, ReactiveFormsModule } from '@angular/forms';
import { RouterModule } from '@angular/router';
import { TranslateModule } from '@ngx-translate/core';
import { FooterComponent } from './components/footer/footer.component';
import { HeaderComponent } from './components/header/header.component';
import { SidenavComponent } from './components/sidenav/sidenav.component';
import { FileUploadComponent } from './components/file-upload/file-upload.component';
import { ChipsModule } from 'primeng/chips';
import { TabViewModule } from 'primeng/tabview';
import { TabMenuModule } from 'primeng/tabmenu';
import { InputTextModule } from 'primeng/inputtext';
import { MultiSelectModule } from 'primeng/multiselect';
import { DropdownModule } from 'primeng/dropdown';
import { ButtonModule } from 'primeng/button';
import { DividerModule } from 'primeng/divider';
import { InputTextareaModule } from 'primeng/inputtextarea';
import { ImageModule } from 'primeng/image';
import { Panel, PanelModule } from 'primeng/panel';
import { AvatarModule } from 'primeng/avatar';
import { CarouselModule } from 'primeng/carousel';
import { DialogModule } from 'primeng/dialog';
import { CarouselComponent } from './components/carousel/carousel.component';
import { CopyComponent } from './components/copy/copy.component';
import { CardModule } from 'primeng/card';
import { TooltipModule } from 'primeng/tooltip';
import { ToastModule } from 'primeng/toast';
import { MessageService } from 'primeng/api';
import { RadioButtonModule } from 'primeng/radiobutton';
import { InputSwitchModule } from 'primeng/inputswitch';
import { CheckboxModule } from 'primeng/checkbox';
import { TableModule } from 'primeng/table';
import { ImagePickerComponent } from './components/image-picker/image-picker.component';
import { ImageMaskComponent } from './components/image-mask/image-mask.component';
import { ImagePreviewComponent } from './components/image-preview/image-preview.component';
import { AutoFileUploadComponent } from './components/auto-file-upload/auto-file-upload.component';
import { ChatComponent } from './components/chat/chat.component';
import { DownloadComponent } from './components/download/download.component';
import { TextAnnotationComponent } from './components/text-annotation/text-annotation.component';
import { ConditionalDropdownComponent } from './components/conditional-dropdown/conditional-dropdown.component';
import { FetchDropdownComponent } from './components/fetch-dropdown/fetch-dropdown.component';
import { AudioRecorderComponent } from './components/audio-recorder/audio-recorder.component';
import { DragDropDirective } from './components/audio-recorder/drag-drop.directive';
import { RatingModule } from 'primeng/rating';
import { ViewSelectComponent } from './components/view-select/view-select.component';
import { DownloadfileComponent } from './components/downloadfile/downloadfile.component';
import { ComparisonDropdownComponent } from './components/comparison-dropdown/comparison-dropdown.component';
import { ViewSelectTableComponent } from './components/view-select-table/view-select-table.component';
import { CheckboxComponent } from './components/checkbox/checkbox.component';
import { RadioButtonComponent } from './components/radio-button/radio-button.component';
import { SwitchComponent } from './components/switch/switch.component';
import { SearchDropdownComponent } from './components/search-dropdown/search-dropdown.component';
import { MultiselectModelComponent } from './components/multiselect-model/multiselect-model.component';
import { ClickOutsideDirective, ListFilterPipe } from './components/multiselect-model';
import { FeedbackFormComponent } from './components/feedback-form/feedback-form.component';
import { FeedbackItemComponent } from './components/feedback-form/feedback-item/feedback-item.component';
import { CustomRatingComponent } from './components/feedback-form/feedback-item/custom-rating/custom-rating.component';
import { SynthDataGenComponent } from './components/synth-data-gen/synth-data-gen.component';
import { SynthDataGenOutputComponent } from './components/synth-data-gen-output/synth-data-gen-output.component';
import { CodeCommitComponent } from './components/code-commit/code-commit.component';
import { SelectableTableComponent } from './components/selectable-table/selectable-table.component';
import { WorkItemComponent } from './sdlc-components/work-item/work-item.component';
import { MarkdownModule } from 'ngx-markdown';
import 'prismjs';
import 'prismjs/components/prism-typescript.min.js';
import 'prismjs/plugins/line-numbers/prism-line-numbers.js';
import 'prismjs/plugins/line-highlight/prism-line-highlight.js';
import { MarkdownComponent } from './components/markdown/markdown.component';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatSidenavContainer, MatSidenavModule } from '@angular/material/sidenav';
import { MatToolbarModule } from '@angular/material/toolbar';
import { MatDividerModule } from '@angular/material/divider';
import { MatListModule } from '@angular/material/list';
import { MatMenuModule } from '@angular/material/menu';
import { SidebarModule } from 'primeng/sidebar';
import { RippleModule } from 'primeng/ripple';
import { StyleClassModule } from 'primeng/styleclass';
import { LMarkdownEditorModule } from 'ngx-markdown-editor';
import { ImageCardComponent } from './components/image_card/image_card.component';
import { DownloadExcelComponent } from './components/download-excel/download-excel.component';
import { FileSaverModule } from 'ngx-filesaver';
import { ProjectWorkItemsComponent } from './sdlc-components/project-work-items/project-work-items.component';
import { StringifyPipe } from './pipes/stringify.pipe';
import { Nl2brPipe } from './pipes/nl2br.pipe';
import { StoryRefinementComponent } from './sdlc-components/story-refinement/story-refinement.component';
import { MarkdownArrayEditorComponent } from './components/markdown/markdown_array_editor/markdown_array_editor.component';
import { MarkdownListitemComponent } from './components/markdown/markdown_array_editor/markdown_listitem/markdown_listitem.component';
import { AuthgenWsComponent } from './components/autogen_ws/autogen_ws.component';
import { ScrollPanelModule } from 'primeng/scrollpanel';
import { FieldsetModule } from 'primeng/fieldset';
import { VirtualScrollerModule } from 'primeng/virtualscroller';
// import { QuillModule } from 'ngx-quill';
import { CodeGeneratorComponent } from './components/code-generator/code-generator.component';
@NgModule({
  declarations: [
    FooterComponent,
    HeaderComponent,
    SidenavComponent,
    FileUploadComponent,
    CarouselComponent,
    CopyComponent,
    ImagePickerComponent,
    ImageMaskComponent,
    ImagePreviewComponent,
    AutoFileUploadComponent,
    ChatComponent,
    DownloadComponent,
    TextAnnotationComponent,
    ConditionalDropdownComponent,
    FetchDropdownComponent,
    AudioRecorderComponent,
    DragDropDirective,
    ViewSelectComponent,
    DownloadfileComponent,
    ComparisonDropdownComponent,
    ViewSelectTableComponent,
    CheckboxComponent,
    RadioButtonComponent,
    SwitchComponent,
    SearchDropdownComponent,
    MultiselectModelComponent,
    ClickOutsideDirective,
    ListFilterPipe,
    StringifyPipe,
    Nl2brPipe,
    FeedbackFormComponent,
    FeedbackItemComponent,
    CustomRatingComponent,
    SynthDataGenComponent,
    SynthDataGenOutputComponent,
    MarkdownComponent,
    CodeCommitComponent,
    SelectableTableComponent,
    WorkItemComponent,
    ImageCardComponent,
    DownloadExcelComponent,
    ProjectWorkItemsComponent,
    StoryRefinementComponent,
    MarkdownArrayEditorComponent,
    MarkdownListitemComponent,
    AuthgenWsComponent,
    CodeGeneratorComponent,
  ],
  imports: [
    CommonModule,
    RouterModule,
    TranslateModule,
    FormsModule,
    ReactiveFormsModule,
    ChipsModule,
    TabViewModule,
    TabMenuModule,
    InputTextModule,
    MultiSelectModule,
    DropdownModule,
    ButtonModule,
    DividerModule,
    PanelModule,
    AvatarModule,
    InputTextareaModule,
    ImageModule,
    CarouselModule,
    DialogModule,
    CardModule,
    TooltipModule,
    ToastModule,
    RatingModule,
    TableModule,
    RadioButtonModule,
    InputSwitchModule,
    CheckboxModule,
    MatSidenavModule,
    MatButtonModule,
    MatIconModule,
    MatToolbarModule,
    MatDividerModule,
    MatListModule,
    MatMenuModule,
    SidebarModule,
    TableModule,
    ButtonModule,
    RippleModule,
    AvatarModule,
    StyleClassModule,
    MarkdownModule.forRoot(),
    LMarkdownEditorModule,
    FileSaverModule,
    ScrollPanelModule,
    FieldsetModule,
    VirtualScrollerModule,
  ],
  exports: [
    TranslateModule,
    FormsModule,
    ReactiveFormsModule,
    ChipsModule,
    TabViewModule,
    TabMenuModule,
    InputTextModule,
    InputTextareaModule,
    MultiSelectModule,
    DropdownModule,
    ButtonModule,
    DividerModule,
    ImageModule,
    PanelModule,
    CarouselModule,
    DialogModule,
    CardModule,
    TooltipModule,
    ToastModule,
    FooterComponent,
    HeaderComponent,
    SidenavComponent,
    FileUploadComponent,
    CarouselComponent,
    CopyComponent,
    ImagePickerComponent,
    ImageMaskComponent,
    ImagePreviewComponent,
    AutoFileUploadComponent,
    ChatComponent,
    DownloadComponent,
    TextAnnotationComponent,
    ConditionalDropdownComponent,
    FetchDropdownComponent,
    AudioRecorderComponent,
    RatingModule,
    ViewSelectComponent,
    DownloadfileComponent,
    TableModule,
    ComparisonDropdownComponent,
    ViewSelectTableComponent,
    CheckboxComponent,
    RadioButtonComponent,
    SwitchComponent,
    CodeCommitComponent,
    RadioButtonModule,
    InputSwitchModule,
    CheckboxModule,
    SearchDropdownComponent,
    MultiselectModelComponent,
    FeedbackFormComponent,
    SynthDataGenComponent,
    SynthDataGenOutputComponent,
    MarkdownComponent,
    WorkItemComponent,
    ProjectWorkItemsComponent,
    StoryRefinementComponent,
    MatSidenavModule,
    MatButtonModule,
    MatIconModule,
    MatToolbarModule,
    MatDividerModule,
    MatListModule,
    MatMenuModule,
    SidebarModule,
    ButtonModule,
    RippleModule,
    AvatarModule,
    StyleClassModule,
    ImageCardComponent,
    DownloadExcelComponent,
    FileSaverModule,
    MarkdownArrayEditorComponent,
    MarkdownListitemComponent,
    AuthgenWsComponent,
    ScrollPanelModule,
    FieldsetModule,
    VirtualScrollerModule,
    CodeGeneratorComponent,
  ],
  providers: [MessageService, ListFilterPipe, MatSidenavContainer, StringifyPipe, Nl2brPipe],
})
export class SharedModule {}
