# Which hand holds your phone

## In plain terms

The app estimates whether you are holding your phone in your left or
right hand, with a confidence score.

## The code

A structure called `ohr_predict` with `left_percent`, `right_percent`,
`confidence`, and a `hand` value. It sits in the same device bundle as
the lie-down score and rides along with video requests. A related
model name, `ohr_android`, appears in the app's model inventory.

## What it means for you

Handedness is a small detail that can fine-tune an interface, for
example where buttons sit. It is also one more behavioral fingerprint:
combined with dozens of other small signals, it helps distinguish your
usage pattern from someone else's. There is no setting for it.

## Proof

`ohr_predict` is string index 57333 in `classes4.dex`.
Schema: `snippets/request-schema.md`.
