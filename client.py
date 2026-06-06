import tkinter as tk
from tkinter import messagebox, ttk
import requests

SERVER_URL = 'http://localhost:5000'

COLORS = {
    'bg': '#080808',
    'surface': '#111111',
    'surface_raised': '#181818',
    'surface_hover': '#1f1f1f',
    'input': '#1c1c1c',
    'border': '#2a2a2a',
    'border_accent': '#3d2200',
    'orange': '#ff6b00',
    'orange_light': '#ff8533',
    'orange_dark': '#cc5500',
    'orange_dim': '#4a2800',
    'text': '#f0f0f0',
    'text_secondary': '#a0a0a0',
    'text_muted': '#606060',
    'accent_line': '#ff6b00',
}


def setup_scrollbar_styles():
    style = ttk.Style()
    style.theme_use('clam')
    style.layout('Orange.Vertical.TScrollbar', style.layout('Vertical.TScrollbar'))
    style.configure(
        'Orange.Vertical.TScrollbar',
        background=COLORS['orange'],
        troughcolor=COLORS['surface_raised'],
        bordercolor=COLORS['border'],
        arrowcolor=COLORS['text_muted'],
        darkcolor=COLORS['orange_dark'],
        lightcolor=COLORS['orange_light'],
        gripcount=0,
    )
    style.map(
        'Orange.Vertical.TScrollbar',
        background=[
            ('active', COLORS['orange_light']),
            ('pressed', COLORS['orange_dark']),
        ],
    )


def bind_text_mousewheel(widget, text_widget):
    def on_mousewheel(event):
        text_widget.yview_scroll(int(-1 * (event.delta / 120)), 'units')
        return 'break'

    widget.bind('<MouseWheel>', on_mousewheel)


class StyledButton(tk.Frame):
    def __init__(self, parent, text, command, variant='primary', **kwargs):
        super().__init__(parent, bg=parent['bg'] if 'bg' in parent.keys() else COLORS['bg'])
        self.command = command
        self.variant = variant
        self._hover = False

        if variant == 'primary':
            self.bg_normal = COLORS['orange']
            self.bg_hover = COLORS['orange_light']
            self.fg = '#000000'
        elif variant == 'secondary':
            self.bg_normal = COLORS['surface_raised']
            self.bg_hover = COLORS['surface_hover']
            self.fg = COLORS['text']
        else:
            self.bg_normal = 'transparent'
            self.bg_hover = COLORS['surface_raised']
            self.fg = COLORS['text_secondary']

        self.configure(cursor='hand2')
        self.label = tk.Label(
            self, text=text,
            bg=self.bg_normal if variant != 'ghost' else COLORS['bg'],
            fg=self.fg,
            font=('Segoe UI', 10, 'bold'),
            padx=kwargs.get('padx', 18),
            pady=kwargs.get('pady', 9),
            cursor='hand2',
        )
        self.label.pack()

        if variant == 'primary':
            self.label.configure(
                highlightbackground=COLORS['orange_dark'],
                highlightthickness=0,
            )

        for widget in (self, self.label):
            widget.bind('<Enter>', self._on_enter)
            widget.bind('<Leave>', self._on_leave)
            widget.bind('<Button-1>', self._on_click)

    def _on_enter(self, _):
        self._hover = True
        bg = self.bg_hover if self.variant != 'ghost' else self.bg_hover
        self.label.configure(bg=bg)

    def _on_leave(self, _):
        self._hover = False
        bg = self.bg_normal if self.variant != 'ghost' else COLORS['bg']
        self.label.configure(bg=bg)

    def _on_click(self, _):
        if self.command:
            self.command()


def first_line_preview(text, max_len=85):
    normalized = text.replace('\r\n', '\n').strip()
    line = normalized.split('\n')[0].strip()
    has_more = '\n' in normalized or len(normalized) > len(line)
    if len(line) > max_len:
        line = line[:max_len].rstrip()
        has_more = True
    if has_more and line:
        line += '...'
    return line or '...'


class AddAdWindow:
    def __init__(self, parent, refresh_callback):
        self.refresh_callback = refresh_callback
        self.window = tk.Toplevel(parent)
        self.window.title('Новое объявление')
        self.window.geometry('540x480')
        self.window.resizable(False, False)
        self.window.configure(bg=COLORS['bg'])
        self.window.transient(parent)
        self.window.grab_set()

        outer = tk.Frame(self.window, bg=COLORS['bg'])
        outer.pack(fill='both', expand=True, padx=28, pady=28)

        accent = tk.Frame(outer, bg=COLORS['orange'], height=3)
        accent.pack(fill='x')

        header = tk.Frame(outer, bg=COLORS['surface'], pady=16, padx=20)
        header.pack(fill='x', pady=(0, 20))
        tk.Label(
            header, text='Новое объявление',
            bg=COLORS['surface'], fg=COLORS['orange'],
            font=('Segoe UI', 16, 'bold'),
        ).pack(anchor='w')
        tk.Label(
            header, text='Ваше сообщение будет опубликовано анонимно',
            bg=COLORS['surface'], fg=COLORS['text_secondary'],
            font=('Segoe UI', 9),
        ).pack(anchor='w', pady=(4, 0))

        form = tk.Frame(outer, bg=COLORS['bg'])
        form.pack(fill='both', expand=True)

        tk.Label(
            form, text='ЗАГОЛОВОК',
            bg=COLORS['bg'], fg=COLORS['text_muted'],
            font=('Segoe UI', 8, 'bold'),
        ).pack(anchor='w', pady=(0, 6))

        title_wrap = tk.Frame(form, bg=COLORS['border'], padx=1, pady=1)
        title_wrap.pack(fill='x', pady=(0, 16))
        self.title_entry = tk.Entry(
            title_wrap, bg=COLORS['input'], fg=COLORS['text'],
            insertbackground=COLORS['orange'],
            relief='flat', font=('Segoe UI', 11),
        )
        self.title_entry.pack(fill='x', ipady=10, padx=1, pady=1)
        self.title_entry.bind('<FocusIn>', lambda e: title_wrap.configure(bg=COLORS['orange']))
        self.title_entry.bind('<FocusOut>', lambda e: title_wrap.configure(bg=COLORS['border']))

        tk.Label(
            form, text='ТЕКСТ',
            bg=COLORS['bg'], fg=COLORS['text_muted'],
            font=('Segoe UI', 8, 'bold'),
        ).pack(anchor='w', pady=(0, 6))

        text_wrap = tk.Frame(form, bg=COLORS['border'], padx=1, pady=1)
        text_wrap.pack(fill='both', expand=True, pady=(0, 20))
        text_container = tk.Frame(text_wrap, bg=COLORS['input'])
        text_container.pack(fill='both', expand=True, padx=1, pady=1)

        self.text_area = tk.Text(
            text_container, bg=COLORS['input'], fg=COLORS['text'],
            insertbackground=COLORS['orange'],
            relief='flat', font=('Segoe UI', 10),
            height=8, wrap='word',
            selectbackground=COLORS['orange_dim'],
            selectforeground=COLORS['text'],
            bd=0, highlightthickness=0,
        )
        text_scroll = ttk.Scrollbar(
            text_container, orient='vertical', command=self.text_area.yview,
            style='Orange.Vertical.TScrollbar',
        )
        self.text_area.configure(yscrollcommand=text_scroll.set)
        self.text_area.pack(side='left', fill='both', expand=True)
        text_scroll.pack(side='right', fill='y')
        bind_text_mousewheel(self.text_area, self.text_area)
        bind_text_mousewheel(text_container, self.text_area)
        self.text_area.bind('<FocusIn>', lambda e: text_wrap.configure(bg=COLORS['orange']))
        self.text_area.bind('<FocusOut>', lambda e: text_wrap.configure(bg=COLORS['border']))

        btn_row = tk.Frame(form, bg=COLORS['bg'])
        btn_row.pack(fill='x')

        cancel_btn = StyledButton(btn_row, 'Отмена', self.window.destroy, variant='secondary', padx=16, pady=8)
        cancel_btn.pack(side='right', padx=(8, 0))

        publish_btn = StyledButton(btn_row, 'Опубликовать', self.publish, variant='primary', padx=20, pady=8)
        publish_btn.pack(side='right')

        self.title_entry.focus_set()

    def publish(self):
        title = self.title_entry.get().strip()
        text = self.text_area.get('1.0', tk.END).strip()
        if not title or not text:
            messagebox.showwarning('Внимание', 'Заполните заголовок и текст', parent=self.window)
            return
        try:
            response = requests.post(
                f'{SERVER_URL}/api/add',
                json={'title': title, 'text': text},
                timeout=5,
            )
            if response.status_code == 200:
                self.window.destroy()
                self.refresh_callback()
            else:
                error = response.json().get('error', 'Неизвестная ошибка')
                messagebox.showerror('Ошибка', error, parent=self.window)
        except Exception as e:
            messagebox.showerror('Ошибка', f'Сервер недоступен: {e}', parent=self.window)


class AdViewWindow:
    def __init__(self, parent, ad):
        self.window = tk.Toplevel(parent)
        self.window.title(ad['title'])
        self.window.geometry('560x420')
        self.window.minsize(420, 300)
        self.window.configure(bg=COLORS['bg'])
        self.window.transient(parent)
        self.window.grab_set()

        outer = tk.Frame(self.window, bg=COLORS['bg'])
        outer.pack(fill='both', expand=True, padx=28, pady=28)

        accent = tk.Frame(outer, bg=COLORS['orange'], height=3)
        accent.pack(fill='x')

        header = tk.Frame(outer, bg=COLORS['surface'], padx=20, pady=16)
        header.pack(fill='x', pady=(0, 16))

        tk.Label(
            header, text=ad['title'],
            bg=COLORS['surface'], fg=COLORS['orange'],
            font=('Segoe UI', 15, 'bold'), wraplength=480, justify='left',
        ).pack(anchor='w')

        tk.Label(
            header, text=ad['date'],
            bg=COLORS['surface'], fg=COLORS['text_muted'],
            font=('Segoe UI', 9),
        ).pack(anchor='w', pady=(6, 0))

        body_wrap = tk.Frame(outer, bg=COLORS['border'], padx=1, pady=1)
        body_wrap.pack(fill='both', expand=True, pady=(0, 16))
        body_container = tk.Frame(body_wrap, bg=COLORS['input'])
        body_container.pack(fill='both', expand=True, padx=1, pady=1)

        self.text_widget = tk.Text(
            body_container, bg=COLORS['input'], fg=COLORS['text_secondary'],
            font=('Segoe UI', 10), wrap='word', relief='flat',
            bd=0, highlightthickness=0, padx=14, pady=14,
            yscrollcommand=None,
        )
        text_scroll = ttk.Scrollbar(
            body_container, orient='vertical', command=self.text_widget.yview,
            style='Orange.Vertical.TScrollbar',
        )
        self.text_widget.configure(yscrollcommand=text_scroll.set)
        self.text_widget.insert('1.0', ad['text'])
        self.text_widget.configure(state='disabled', cursor='arrow')
        self.text_widget.pack(side='left', fill='both', expand=True)
        text_scroll.pack(side='right', fill='y')

        for widget in (self.text_widget, body_container, body_wrap, outer):
            bind_text_mousewheel(widget, self.text_widget)

        self._scroll_handler = lambda e: self._scroll_text(e)
        self.window.bind_all('<MouseWheel>', self._scroll_handler)
        self.window.protocol('WM_DELETE_WINDOW', self._close)

        StyledButton(outer, 'Закрыть', self._close, variant='secondary', padx=20, pady=8).pack(anchor='e')

    def _scroll_text(self, event):
        self.text_widget.yview_scroll(int(-1 * (event.delta / 120)), 'units')
        return 'break'

    def _close(self):
        self.window.unbind_all('<MouseWheel>')
        self.window.destroy()


class AdCard(tk.Frame):
    def __init__(self, parent, ad, on_open):
        super().__init__(parent, bg=COLORS['bg'])
        self.ad = ad
        self.on_open = on_open
        self._children = []

        wrapper = tk.Frame(self, bg=COLORS['bg'], cursor='hand2')
        wrapper.pack(fill='x', pady=5)

        accent = tk.Frame(wrapper, bg=COLORS['orange'], width=3, cursor='hand2')
        accent.pack(side='left', fill='y')
        accent.pack_propagate(False)

        card = tk.Frame(wrapper, bg=COLORS['surface_raised'], cursor='hand2')
        card.pack(side='left', fill='both', expand=True)
        self._card = card

        inner = tk.Frame(card, bg=COLORS['surface_raised'], cursor='hand2')
        inner.pack(fill='x', padx=18, pady=12)

        header = tk.Frame(inner, bg=COLORS['surface_raised'], cursor='hand2')
        header.pack(fill='x')

        title = tk.Label(
            header, text=ad['title'],
            font=('Segoe UI', 12, 'bold'),
            fg=COLORS['orange'], bg=COLORS['surface_raised'],
            cursor='hand2',
        )
        title.pack(side='left', anchor='w')

        date = tk.Label(
            header, text=ad['date'],
            font=('Segoe UI', 8),
            fg=COLORS['text_muted'], bg=COLORS['surface_raised'],
            cursor='hand2',
        )
        date.pack(side='right', anchor='e')

        preview = tk.Label(
            inner, text=first_line_preview(ad['text']),
            wraplength=620, justify='left',
            font=('Segoe UI', 10),
            fg=COLORS['text_secondary'],
            bg=COLORS['surface_raised'],
            cursor='hand2',
        )
        preview.pack(anchor='w', pady=(8, 0))

        self._children = [wrapper, accent, card, inner, header, title, date, preview]

        for widget in self._children:
            widget.bind('<Enter>', self._hover_in)
            widget.bind('<Leave>', self._hover_out)
            widget.bind('<Button-1>', self._open)

    def _set_bg(self, color):
        self._card.configure(bg=color)
        for w in self._children:
            try:
                w.configure(bg=color)
            except tk.TclError:
                pass

    def _hover_in(self, _):
        self._set_bg(COLORS['surface_hover'])

    def _hover_out(self, _):
        self._set_bg(COLORS['surface_raised'])

    def _open(self, _):
        if self.on_open:
            self.on_open(self.ad)


class AdBoardApp:
    def __init__(self, root):
        self.root = root
        self.root.title('Анонимная доска объявлений')
        self.root.geometry('820x680')
        self.root.configure(bg=COLORS['bg'])
        self.root.minsize(640, 480)

        setup_scrollbar_styles()
        self._build_header()
        self._build_toolbar()
        self._build_feed()
        self._bind_scroll()
        self.load_ads()

    def _bind_scroll(self):
        self.feed_inner.bind('<Enter>', self._activate_scroll)
        self.feed_inner.bind('<Leave>', self._deactivate_scroll)
        self.scrollable_frame.bind('<MouseWheel>', self._on_mousewheel)
        self.canvas.bind('<MouseWheel>', self._on_mousewheel)

    def _activate_scroll(self, _):
        self.root.bind_all('<MouseWheel>', self._on_mousewheel)

    def _deactivate_scroll(self, event):
        widget = self.root.winfo_containing(event.x_root, event.y_root)
        if widget is not None:
            current = widget
            while current is not None:
                if current == self.feed_inner:
                    return
                current = current.master
        self.root.unbind_all('<MouseWheel>')

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), 'units')

    def _build_header(self):
        header_outer = tk.Frame(self.root, bg=COLORS['bg'])
        header_outer.pack(fill='x', padx=24, pady=(20, 0))

        header = tk.Frame(header_outer, bg=COLORS['surface'])
        header.pack(fill='x')

        accent = tk.Frame(header, bg=COLORS['orange'], height=4)
        accent.pack(fill='x')

        inner = tk.Frame(header, bg=COLORS['surface'], padx=24, pady=18)
        inner.pack(fill='x')

        top_row = tk.Frame(inner, bg=COLORS['surface'])
        top_row.pack(fill='x')

        tk.Label(
            top_row, text='АНОНИМНАЯ ДОСКА',
            bg=COLORS['surface'], fg=COLORS['orange'],
            font=('Segoe UI', 20, 'bold'),
        ).pack(side='left')

        tk.Label(
            inner, text='Публикуйте и читайте объявления без регистрации',
            bg=COLORS['surface'], fg=COLORS['text_secondary'],
            font=('Segoe UI', 10),
        ).pack(anchor='w', pady=(6, 0))

    def _build_toolbar(self):
        toolbar = tk.Frame(self.root, bg=COLORS['bg'], padx=24, pady=16)
        toolbar.pack(fill='x')

        left = tk.Frame(toolbar, bg=COLORS['bg'])
        left.pack(side='left')

        StyledButton(left, '+  Новое объявление', self.open_add_window, variant='primary').pack(side='left', padx=(0, 8))
        StyledButton(left, 'Обновить', self.load_ads, variant='secondary').pack(side='left')

        right = tk.Frame(toolbar, bg=COLORS['bg'])
        right.pack(side='right')

        self.count_label = tk.Label(
            right, text='0 объявлений',
            bg=COLORS['bg'], fg=COLORS['text_muted'],
            font=('Segoe UI', 9),
        )
        self.count_label.pack(side='right')

        self.feed_label = tk.Label(
            right, text='ЛЕНТА',
            bg=COLORS['bg'], fg=COLORS['text_muted'],
            font=('Segoe UI', 8, 'bold'),
        )
        self.feed_label.pack(side='right', padx=(0, 12))

    def _build_feed(self):
        feed_outer = tk.Frame(self.root, bg=COLORS['bg'])
        feed_outer.pack(fill='both', expand=True, padx=24, pady=(0, 20))

        feed_border = tk.Frame(feed_outer, bg=COLORS['border'], padx=1, pady=1)
        feed_border.pack(fill='both', expand=True)

        feed_inner = tk.Frame(feed_border, bg=COLORS['surface'])
        feed_inner.pack(fill='both', expand=True)
        self.feed_inner = feed_inner

        self.canvas = tk.Canvas(feed_inner, bg=COLORS['surface'], highlightthickness=0, bd=0)
        self.scrollbar = ttk.Scrollbar(
            feed_inner, orient='vertical', command=self.canvas.yview,
            style='Orange.Vertical.TScrollbar',
        )
        self.scrollable_frame = tk.Frame(self.canvas, bg=COLORS['surface'])

        self.scrollable_frame.bind(
            '<Configure>',
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox('all')),
        )
        self.canvas_window = self.canvas.create_window(
            (0, 0), window=self.scrollable_frame, anchor='nw',
        )
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side='left', fill='both', expand=True, padx=(12, 0), pady=12)
        self.scrollbar.pack(side='right', fill='y', pady=12, padx=(0, 4))

        self.canvas.bind('<Configure>', self._on_canvas_resize)

    def _on_canvas_resize(self, event):
        self.canvas.itemconfig(self.canvas_window, width=event.width - 20)

    def open_add_window(self):
        AddAdWindow(self.root, self.load_ads)

    def open_ad_view(self, ad):
        AdViewWindow(self.root, ad)

    def load_ads(self):
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        try:
            response = requests.get(f'{SERVER_URL}/api/list', timeout=5)
            if response.status_code == 200:
                ads = response.json()
                self.count_label.configure(text=self._pluralize(len(ads)))

                if not ads:
                    self._show_empty_state()
                else:
                    for ad in ads:
                        AdCard(self.scrollable_frame, ad, self.open_ad_view).pack(fill='x', padx=12, pady=2)
                    self._bind_card_scroll()
            else:
                self._show_error_state('Не удалось загрузить объявления')
        except Exception:
            self._show_error_state('Сервер недоступен.\nЗапустите server.py и нажмите «Обновить».')
            self.count_label.configure(text='—')

        self.canvas.yview_moveto(0)

    def _bind_card_scroll(self):
        for card in self.scrollable_frame.winfo_children():
            card.bind('<MouseWheel>', self._on_mousewheel)
            for widget in card.winfo_children():
                self._bind_wheel_recursive(widget)

    def _bind_wheel_recursive(self, widget):
        widget.bind('<MouseWheel>', self._on_mousewheel)
        for child in widget.winfo_children():
            self._bind_wheel_recursive(child)

    def _pluralize(self, n):
        if n % 10 == 1 and n % 100 != 11:
            word = 'объявление'
        elif 2 <= n % 10 <= 4 and (n % 100 < 10 or n % 100 >= 20):
            word = 'объявления'
        else:
            word = 'объявлений'
        return f'{n} {word}'

    def _show_empty_state(self):
        frame = tk.Frame(self.scrollable_frame, bg=COLORS['surface'])
        frame.pack(fill='both', expand=True, pady=60)

        tk.Label(
            frame, text='Пока пусто',
            bg=COLORS['surface'], fg=COLORS['text'],
            font=('Segoe UI', 14, 'bold'),
        ).pack()

        tk.Label(
            frame, text='Станьте первым — опубликуйте объявление',
            bg=COLORS['surface'], fg=COLORS['text_muted'],
            font=('Segoe UI', 10),
        ).pack(pady=(8, 20))

        StyledButton(frame, '+  Создать объявление', self.open_add_window, variant='primary').pack()

    def _show_error_state(self, msg):
        frame = tk.Frame(self.scrollable_frame, bg=COLORS['surface'])
        frame.pack(fill='both', expand=True, pady=60)

        tk.Label(
            frame, text='Нет соединения',
            bg=COLORS['surface'], fg='#cc4444',
            font=('Segoe UI', 14, 'bold'),
        ).pack()

        tk.Label(
            frame, text=msg,
            bg=COLORS['surface'], fg=COLORS['text_muted'],
            font=('Segoe UI', 10),
            justify='center',
        ).pack(pady=(8, 20))

        StyledButton(frame, 'Повторить', self.load_ads, variant='secondary').pack()


if __name__ == '__main__':
    root = tk.Tk()
    AdBoardApp(root)
    root.mainloop()
