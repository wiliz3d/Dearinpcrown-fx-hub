from django.shortcuts import render
from .forms import ConverterForm
# from services.converter.converter_service import *
from .services.converter.converter_service import *



def public_converter(request):
    """
    Public currency converter — no login required.
    GET shows an empty form; POST performs the conversion and re-renders
    with the result and an explanation of which rate was used.
    """

    result = None
    error = None

    if request.method == 'POST':
        form = ConverterForm(request.POST)
        if form.is_valid():
            amount = form.cleaned_data['amount']
            foreign_code = form.cleaned_data['foreign_currency']
            direction = form.cleaned_data['direction']
            rate_source = form.cleaned_data['rate_source']

            from_code = foreign_code if direction == 'foreign_to_ngn' else 'NGN'
            to_code = 'NGN' if direction == 'foreign_to_ngn' else foreign_code

            try:
                result = convert(amount, from_code, to_code, rate_source)
            except ConversionError as e:
                error = str(e)
    else:
        form = ConverterForm()


    return render(request, 'converter/convert.html', {
        'form': form,
        'result': result,
        'error': error,
    })



