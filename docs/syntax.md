# Question syntax

Everything the parser understands, and the places where indentation decides
whether it works. [`examples/questions.md`](../examples/questions.md) uses all of it.

## The header

The first `#` heading becomes the quiz title. Three fields are read by name, and the names
are fixed:

```md
# Complete Sample Test

* **Autor:** Ismael Sallami Moreno
* **Descripción:** A test with every supported element.
* **Titulación:** Doble Grado en Ingeniería Informática y ADE
```

They have to be written exactly like that, `**Autor:**` included. A field that is missing
falls back to a default rather than failing.

## Questions and options

```md
1. Which of these is a markup language?

    - (x) Markdown
    - ( ) Python
    - ( ) C++
```

- `(x)` marks a correct option, `( )` a wrong one. **The space inside the wrong ones
  matters**: `()` is not recognised.
- More than one `(x)` makes the question multiple-answer, and the quiz then requires all of
  them to be ticked.
- **The numbers you write are ignored.** The output is renumbered 1, 2, 3… so you can
  reorder or paste in questions without renumbering anything.
- Every generated quiz shuffles its questions unless you turn that off.

## Explanations

A line starting with `>` right after the options becomes an explanation, shown behind a
*Ver explicación* button and revealed with the answers:

```md
1. Job rotation is for redesigning a job with a low level of specialisation.

    - ( ) True
    - (x) False

    > False: rotation is what you reach for when specialisation is high.
```

Questions without that line get no button.

## Sections

HTML comments have two uses, depending on one checkbox in the window:

- **Sections on**: each comment becomes an `<h2>` that groups the questions after it.
- **Sections off**: comments are dropped, and work as notes in the `.md`.

```md
<!-- Topic 1: fundamentals -->

1. First question of the topic
```

## Inline formatting

`**bold**`, `*italics*` and `` `code` `` all work inside a statement or an option, because
each one is run through Markdown on its own.

## Images

```md
![A description](path/or/url)
```

Raw HTML also works, which is the way to control the size:

```md
<br><img src="./media/diagram.png" alt="description" width="300">
```

## Formulas

MathJax is loaded by every template. Use `$$…$$`, or `\\(…\\)` for inline:

```md
$$ \frac{3}{4} $$
```

Two dollar signs, not one.

## Audio and video

The syntax is documented and the keywords `audio` and `video` are fixed:

```md
![audio](media/audio1.mp3)
![video](media/video1.mp4)
```

**It does not work yet.** Nothing in the code turns those into `<audio>` or `<video>`: they
go through Markdown and come out as `<img>`, which no browser plays. `tests/test_core.py`
asserts that, so the day it is implemented the test fails and this page gets fixed.

## Tables and code blocks

They are written in normal Markdown, and **they do not come out as tables or as code
blocks**. Options and statements are joined into a single line before Markdown runs, and
both fences and pipe tables need lines of their own. A table comes out as its pipes; a
fenced block comes out as inline `<code>` with the language name inside it.

For anything that has to look right, paste it as an image. The tests assert this behaviour
too.

## Indentation

Options are indented under their question. Get that wrong and the parser sees a question
with no options, or an option belonging to the previous one. It is the single most common
mistake when writing these files.
