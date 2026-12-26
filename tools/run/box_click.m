// box_click.m: loaded into the game by sbi_window.sh (DYLD_INSERT_LIBRARIES), never part of a kit. When the game shows a message box, it
// writes its text, takes a picture of it, waits three seconds and presses its button, as a player would. No permission of macOS is needed: it is the game's own window.
#import <Cocoa/Cocoa.h>
static NSWindow *last; static int seen, ticks;
static void texts(NSView *v, NSMutableArray *t) {
    if ([v isKindOfClass:[NSTextField class]] && [[(NSTextField *)v stringValue] length]) [t addObject:[(NSTextField *)v stringValue]];
    for (NSView *s in v.subviews) texts(s, t);
}
static NSButton *button(NSView *v) {
    if ([v isKindOfClass:[NSButton class]] && !v.hidden && [[(NSButton *)v title] length]) return (NSButton *)v;
    for (NSView *s in v.subviews) { NSButton *b = button(s); if (b) return b; }
    return nil;
}
static void look(void) {
    NSWindow *w = NSApp.modalWindow;
    if (!w || !w.visible) { last = nil; return; }
    if (w != last) { last = w; ticks = 0; seen++; return; }
    if (++ticks == 2) {
        NSMutableArray *t = [NSMutableArray array]; NSView *v = w.contentView; texts(v, t);
        NSButton *b = button(v); NSBitmapImageRep *r = [v bitmapImageRepForCachingDisplayInRect:v.bounds]; [v cacheDisplayInRect:v.bounds toBitmapImageRep:r];
        [[r representationUsingType:NSBitmapImageFileTypePNG properties:@{}] writeToFile:[NSString stringWithFormat:@"%s/box%d.png", getenv("BOX_DIR"), seen] atomically:YES];
        fprintf(stderr, "BOX %d: %.0f x %.0f, on the screen: %s, button \"%s\": %s\n", seen, w.frame.size.width, w.frame.size.height, (w.occlusionState & NSWindowOcclusionStateVisible) ? "yes" : "covered or asleep",
                b.title.UTF8String, [[t componentsJoinedByString:@" / "] stringByReplacingOccurrencesOfString:@"\n" withString:@" "].UTF8String);
    }
    if (ticks == 6) { NSButton *b = button(w.contentView); fprintf(stderr, "BOX %d: button pressed\n", seen); [b performClick:nil]; }
}
__attribute__((constructor)) static void go(void) {
    dispatch_async(dispatch_get_main_queue(), ^{ NSTimer *t = [NSTimer timerWithTimeInterval:0.5 repeats:YES block:^(NSTimer *x) { look(); }];
        [[NSRunLoop mainRunLoop] addTimer:t forMode:NSRunLoopCommonModes]; [[NSRunLoop mainRunLoop] addTimer:t forMode:NSModalPanelRunLoopMode]; });
}
